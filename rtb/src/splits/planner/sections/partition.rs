//! A rejection and a successful conversion have to belong to the same pass.
use super::super::{assignment, inputs, prepares_argument};
use super::{append_receiver, ScopeBarriers, Split, Syntax};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableExpr, CmpOp, Expr, Stmt};
use ruff_text_size::Ranged;
use std::collections::HashSet;

fn appended<'a>(stmt: &'a Stmt, list: &str) -> Option<&'a Expr> {
    let call = stmt.as_expr_stmt()?.value.as_call_expr()?;
    let value = call.arguments.args.first()?;
    (append_receiver(call)?.id == list && !value.is_starred_expr() && !has_assignment(value))
        .then_some(value)
}

fn reads(expr: &Expr, name: &str) -> bool {
    !has_assignment(expr) && inputs(expr).any(|n| n == name)
}

/// Setup can choose a configuration on two paths. Neither path may
/// perform independent work or initialize a different binding.
fn prepared_name(stmt: &Stmt) -> Option<&str> {
    if let Stmt::If(branch) = stmt {
        let ([yes], [other]) = (branch.body.as_slice(), branch.elif_else_clauses.as_slice()) else {
            return None;
        };
        let [no] = other.body.as_slice() else {
            return None;
        };
        let (name, a) = assignment(yes)?;
        let (fallback, b) = assignment(no)?;
        return (name == fallback
            && other.test.is_none()
            && !has_assignment(&branch.test)
            && !has_assignment(a)
            && !has_assignment(b))
        .then_some(name);
    }
    let (name, value) = assignment(stmt)?;
    (!has_assignment(value)).then_some(name)
}

/// A local set may record the exact key tested by the preceding skip.
/// No other standalone effect belongs between the two list appends.
fn remembers(test: &Expr, stmt: &Stmt, sets: &HashSet<&str>) -> Option<()> {
    let cmp = test.as_compare_expr()?;
    let ([CmpOp::In], [Expr::Name(seen)]) = (cmp.ops.as_ref(), cmp.comparators.as_ref()) else {
        return None;
    };
    let call = stmt.as_expr_stmt()?.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let [value] = call.arguments.args.as_ref() else {
        return None;
    };
    (method.attr.as_str() == "add"
        && method.value.as_name_expr()?.id == seen.id
        && call.arguments.keywords.is_empty()
        && ComparableExpr::from(value) == ComparableExpr::from(cmp.left.as_ref())
        && sets.contains(seen.id.as_str()))
    .then_some(())
}

/// A temporary must derive from the item and feed a later assignment,
/// skip or append. A second unrelated computation cannot ride along.
fn accepted(body: &[Stmt], sets: &HashSet<&str>, item: &str, output: &str) -> Option<()> {
    let [steps @ .., last] = body else {
        return None;
    };
    let value = appended(last, output)?;
    let mut derived = HashSet::from([item]);
    let mut pending = HashSet::new();
    let mut skipped = false;
    let mut steps = steps.iter().peekable();
    while let Some(stmt) = steps.next() {
        let (target, expr) = if let Stmt::If(branch) = stmt {
            if !branch.elif_else_clauses.is_empty()
                || !matches!(branch.body.as_slice(), [Stmt::Continue(_)])
            {
                return None;
            }
            if matches!(steps.peek(), Some(Stmt::Expr(_))) {
                remembers(&branch.test, steps.next()?, sets)?;
            }
            skipped = true;
            (None, branch.test.as_ref())
        } else {
            let (name, expr) = assignment(stmt)?;
            (Some(name), expr)
        };
        let mut related = false;
        for n in inputs(expr) {
            related |= derived.contains(n);
            pending.remove(n);
        }
        if !related || has_assignment(expr) {
            return None;
        }
        if let Some(name) = target {
            if sets.contains(name) || !derived.insert(name) {
                return None;
            }
            pending.insert(name);
        }
    }
    let mut produced = false;
    for name in inputs(value) {
        pending.remove(name);
        produced |= name != item && derived.contains(name);
    }
    (skipped && produced && pending.is_empty()).then_some(())
}

/// A pair of empty lists and a repacking return don't justify a helper.
/// Require a preceding decision or calculation feeding the loop and
/// a later operation processing the accepted records.
fn caller_uses_partition(
    before: &[Stmt],
    after: &[Stmt],
    split: &Split,
    rejected: &str,
    output: &str,
) -> bool {
    let Some((input, value)) = before.last().and_then(assignment) else {
        return false;
    };
    input != rejected
        && split.inputs.iter().any(|i| i == input)
        && !prepares_argument(value)
        && matches!(value, Expr::BoolOp(_) | Expr::If(_) | Expr::Call(_))
        && after
            .iter()
            .any(|stmt| assignment(stmt).is_some_and(|(_, v)| v.is_call_expr() && reads(v, output)))
}

pub(super) fn classifies(
    body: &[Stmt],
    barriers: &ScopeBarriers,
    syntax: &Syntax,
    split: &Split,
    rejected: &str,
) -> Option<()> {
    let [output] = split.outputs.as_slice() else {
        return None;
    };
    let (before, rest) = body.split_at(body.partition_point(|s| s.end() <= split.range.start()));
    let (inside, after) = rest.split_at(rest.partition_point(|s| s.end() <= split.range.end()));
    let [init, setup @ .., Stmt::For(step)] = inside else {
        return None;
    };
    let (name, Expr::List(list)) = assignment(init)? else {
        return None;
    };
    if init.start() != split.range.start()
        || step.end() != split.range.end()
        || name != output
        || !list.elts.is_empty()
        || setup.is_empty()
        || !step.orelse.is_empty()
        || has_assignment(&step.iter)
        || !caller_uses_partition(before, after, split, rejected, output)
    {
        return None;
    }
    // Only initialization and the two designated appends may touch the lists.
    for (list, count) in [(rejected, 1), (name, 2)] {
        if syntax
            .mentions
            .get(list)?
            .iter()
            .filter(|at| split.range.contains_range(**at))
            .count()
            != count
        {
            return None;
        }
    }
    let item = step.target.as_name_expr()?.id.as_str();
    let mut names = HashSet::from([item]);
    let mut sets = HashSet::new();
    for stmt in setup {
        if !names.insert(prepared_name(stmt)?) {
            return None;
        }
        if let Some((name, Expr::Call(init))) = assignment(stmt) {
            if init.arguments.is_empty() && barriers.builtin(&init.func, "set") {
                sets.insert(name);
            }
        }
    }
    let [Stmt::If(branch), rest @ ..] = step.body.as_slice() else {
        return None;
    };
    let [reject, Stmt::Continue(_)] = branch.body.as_slice() else {
        return None;
    };
    if !branch.elif_else_clauses.is_empty()
        || !reads(&branch.test, item)
        || !reads(appended(reject, rejected)?, item)
    {
        return None;
    }
    accepted(rest, &sets, item, output)
}
