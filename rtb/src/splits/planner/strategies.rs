//! A dispatcher stays readable when each alternative can return one whole
//! helper call, including its own rejection policy and successful result.
use super::{
    assignment, inputs, scope::ScopeBarriers, whole_lines, Operation, Returns, Split, Subject,
    Syntax, Uses,
};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableExpr, CmpOp, Expr, Stmt};
use ruff_text_size::Ranged;
use std::collections::{HashMap, HashSet};

fn pair(stmt: &Stmt) -> Option<(&Expr, &Expr)> {
    let Stmt::Return(ret) = stmt else { return None };
    let [result, detail] = ret.value.as_deref()?.as_tuple_expr()?.elts.as_slice() else {
        return None;
    };
    Some((result, detail))
}

fn reads(expr: &Expr, name: &str) -> bool {
    inputs(expr).any(|n| n == name)
}

/// Each branch needs a second check or field beyond the minimum lookup,
/// rejection and store. A one-line variation alone isn't a separate policy.
fn checked_fields(body: &[Stmt], local: &str, source: &str, base: &str) -> Option<usize> {
    let count = body.iter().take_while(|s| s.is_if_stmt()).count();
    let (guards, fields) = body.split_at(count);
    if body.len() < 3 || guards.is_empty() || fields.is_empty() {
        return None;
    }
    for guard in guards {
        let Stmt::If(branch) = guard else { return None };
        let [reject] = branch.body.as_slice() else {
            return None;
        };
        let (result, reason) = pair(reject)?;
        if !branch.elif_else_clauses.is_empty()
            || !reads(&branch.test, local)
            || has_assignment(&branch.test)
            || !result.is_none_literal_expr()
            || !(reason.is_literal_expr() || reason.is_f_string_expr())
            || has_assignment(reason)
        {
            return None;
        }
    }
    let mut keys = HashSet::new();
    let mut stored = false;
    for field in fields {
        let Stmt::Assign(store) = field else {
            return None;
        };
        let [Expr::Subscript(target)] = store.targets.as_slice() else {
            return None;
        };
        if target.value.as_name_expr()?.id != base
            || !target.slice.is_literal_expr()
            || !keys.insert(ComparableExpr::from(target.slice.as_ref()))
        {
            return None;
        }
        match store.value.as_ref() {
            Expr::Name(n) if n.id == local => stored = true,
            Expr::Call(_) if reads(&store.value, source) && !has_assignment(&store.value) => {}
            _ => return None,
        }
    }
    stored.then_some(fields.len())
}

fn parameter(subject: &Subject, name: &str) -> bool {
    subject
        .flow
        .parameters
        .iter()
        .any(|id| subject.flow.names[id] == name)
}

/// Ask the normal control-flow analysis only about this terminal suffix.
fn terminal_split(subject: &Subject, body: &[Stmt]) -> Option<Split> {
    let last = body.last()?.range();
    let block = subject.flow.blocks.iter().find(|b| {
        b.statements.len() <= 120 && b.statements.last().is_some_and(|s| s.range == last)
    })?;
    let statements = &block.statements[block.statements.len().checked_sub(body.len())?..];
    let uses: Vec<_> = statements
        .iter()
        .map(|st| Uses::new(subject.flow, st))
        .collect();
    let range = body.first()?.range().cover(last);
    subject
        .find_candidates_from(statements, &uses)
        .into_iter()
        .find(|s| s.range == range)
}

fn arm(
    body: &[Stmt],
    base: &str,
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Operation> {
    let [lookup, steps @ .., success] = body else {
        return None;
    };
    let (local, call) = assignment(lookup)?;
    if !call.is_call_expr() || has_assignment(call) || pair(success)?.0.as_name_expr()?.id != base {
        return None;
    }
    let split = terminal_split(subject, body)?;
    let range = split.range;
    let (start, end) = whole_lines(subject.source, range, newlines)?;
    let source = split.inputs.iter().find(|n| *n != base)?;
    if split.returns != Returns::Always
        || barriers.excludes(&split)
        || split.awaits
        || !split.unset.is_empty()
        || !split.outputs.is_empty()
        || !split.updated.is_empty()
        || split.moved != [local]
        || split.inputs.len() != 2
        || !reads(call, source)
        || !parameter(subject, source)
        || parameter(subject, local)
    {
        return None;
    }
    let stores = checked_fields(steps, local, source, base)?;
    // The only references to the dictionary are the stores and the return.
    if syntax
        .mentions
        .get(base)?
        .iter()
        .filter(|at| range.contains_range(**at))
        .count()
        != stores + 1
    {
        return None;
    }
    Some(Operation {
        start,
        end,
        inputs: split.inputs,
        outputs: vec![],
        returns: None,
        fills: Some(base.to_owned()),
        resolved_from: None,
        hidden: split.moved,
        forwarded: vec![],
        guarded_input: None,
        appends_to: None,
        repeated_call: None,
        checks: false,
        children: vec![],
    })
}

/// Normalize a sequence of returning ifs or one if/elif/else chain. An
/// explicit else already owns the default, so nothing can follow it.
fn alternatives(body: &[Stmt]) -> Option<Vec<(Option<&Expr>, &[Stmt])>> {
    let mut arms = Vec::new();
    let mut rest = body;
    while let [Stmt::If(branch), tail @ ..] = rest {
        arms.push((Some(branch.test.as_ref()), branch.body.as_slice()));
        for clause in &branch.elif_else_clauses {
            arms.push((clause.test.as_ref(), clause.body.as_slice()));
            if clause.test.is_none() {
                return tail.is_empty().then_some(arms);
            }
        }
        rest = tail;
    }
    arms.push((None, rest));
    Some(arms)
}

/// A spelling may belong to several arms. Each must bind it independently
/// in its first statement, before any read. Setup and tests stay outside.
fn confined_to_arms(arms: &[&[Stmt]], syntax: &Syntax) -> bool {
    let mut locals = HashMap::<_, Vec<_>>::new();
    for body in arms {
        let [lookup, .., last] = body else {
            return false;
        };
        let Some((name, _)) = assignment(lookup) else {
            return false;
        };
        let Some(mentions) = syntax.mentions.get(name) else {
            return false;
        };
        // Only the binding itself can appear in the lookup statement.
        if mentions
            .iter()
            .filter(|at| lookup.range().contains_range(**at))
            .count()
            != 1
        {
            return false;
        }
        locals
            .entry(name)
            .or_default()
            .push(lookup.range().cover(last.range()));
    }
    locals.into_iter().all(|(name, ranges)| {
        syntax.mentions[name]
            .iter()
            .all(|at| ranges.iter().any(|range| range.contains_range(*at)))
    })
}

pub(super) fn plan(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    let body = match body {
        [Stmt::Expr(doc), rest @ ..] if doc.value.is_string_literal_expr() => rest,
        _ => body,
    };
    let [setup, rest @ ..] = body else {
        return None;
    };
    let (base, Expr::Dict(initial)) = assignment(setup)? else {
        return None;
    };
    if body.len() > 120
        || initial.items.is_empty()
        || !syntax.recursive.is_empty()
        || parameter(subject, base)
    {
        return None;
    }
    let alternatives = alternatives(rest)?;
    let ((None, fallback), choices) = alternatives.split_last()? else {
        return None;
    };
    let mut keys = HashSet::new();
    let mut selector = None;
    let mut arms = Vec::new();
    let detail = pair(fallback.last()?)?.1;
    if choices.len() < 2 || alternatives.len() > 120 || !detail.is_literal_expr() {
        return None;
    }
    for (test, body) in choices {
        let test = test.as_ref()?.as_compare_expr()?;
        let [key] = test.comparators.as_ref() else {
            return None;
        };
        let name = test.left.as_name_expr()?.id.as_str();
        if test.ops.as_ref() != [CmpOp::Eq]
            || !key.is_literal_expr()
            || !keys.insert(ComparableExpr::from(key))
            || !parameter(subject, name)
            || *selector.get_or_insert(name) != name
            || ComparableExpr::from(pair(body.last()?)?.1) != ComparableExpr::from(detail)
        {
            return None;
        }
        arms.push(*body);
    }
    arms.push(fallback);
    if !confined_to_arms(&arms, syntax) {
        return None;
    }
    let selector = selector?;
    let ops = arms
        .into_iter()
        .map(|body| arm(body, base, syntax, subject, barriers, newlines))
        .collect::<Option<Vec<_>>>()?;
    (!ops[0].inputs.iter().any(|n| n == selector)
        && ops.iter().all(|op| op.inputs == ops[0].inputs))
    .then_some(ops)
}
