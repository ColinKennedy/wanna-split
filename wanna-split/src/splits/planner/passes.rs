//! Only recommend these passes as a pair. One pass may prepare an input
//! for the next, or both may contribute to the same ordered result.
mod append;
mod replace;

use super::{
    scope::ScopeBarriers, whole_lines, Operation, Returns, Statement, Subject, Syntax, Uses,
};
use crate::functions::skip_docstring;
use ruff_python_ast::{helpers::any_over_body, Expr, Stmt};
use ruff_text_size::{Ranged, TextRange};
use std::collections::HashSet;

/// Each role needs a distinct binding. Field and slot writes preserve
/// the binding of their owner.
fn preserves(body: &[Stmt], names: &[&str]) -> bool {
    let bindings: HashSet<_> = names.iter().copied().collect();
    bindings.len() == names.len()
        && !any_over_body(
            body,
            |e| matches!(e, Expr::Name(n) if !n.ctx.is_load() && bindings.contains(n.id.as_str())),
        )
}

enum Effect<'a> {
    Append(&'a str),
    FillRows(&'a str),
    Collect(&'a str, &'a str),
    Replace(&'a str),
}

/// Use the same control-flow and scope checks as ordinary candidates.
/// A change through an iteration variable may not appear in split.updated.
fn operation(
    statements: &[Statement],
    effect: Effect,
    pair: TextRange,
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Operation> {
    let flow = subject.flow;
    let range = statements.first()?.range.cover(statements.last()?.range);
    let uses: Vec<_> = statements.iter().map(|st| Uses::new(flow, st)).collect();
    let split = subject
        .find_candidates_from(statements, &uses)
        .into_iter()
        .find(|s| s.range == range)?;
    // Only a nested indexed write has evidence for a fourth input:
    // both axes of the traversal plus the objects supplying the fields.
    let (owner, result, limit) = match effect {
        Effect::Append(name) | Effect::Replace(name) => (name, None, 3),
        Effect::FillRows(name) => (name, None, 4),
        Effect::Collect(name, result) => (name, Some(result), 3),
    };
    let private = |id: usize| {
        split.moved.contains(&flow.names[id]) || split.outputs.contains(&flow.names[id])
    };
    // The trace distinguishes an earlier comprehension variable from
    // a scratch local with the same spelling. No outside statement
    // may rely on a binding that disappears with the two passes.
    let used_outside = flow.blocks.first()?.statements.iter().any(|st| {
        !pair.contains_range(st.range)
            && Uses::new(flow, st)
                .touched
                .iter()
                .any(|id| split.moved.contains(&flow.names[id]))
    });
    if !split.unset.is_empty()
        || split.awaits
        || split.raises
        || split.returns != Returns::Never
        || barriers.excludes(&split)
        || split.inputs.len() > limit
        || !split.inputs.iter().any(|n| n == owner)
        || !split.outputs.iter().map(String::as_str).eq(result)
        || split.updated.iter().any(|n| n != owner)
        || used_outside
        || uses.iter().any(|u| {
            !u.deleted.is_empty()
                || u.written
                    .iter()
                    .any(|id| !private(id) || flow.parameters.contains(id))
                || u.changed
                    .iter()
                    .any(|id| !private(id) && flow.names[id] != owner)
        })
    {
        return None;
    }
    // Reused loop variable spellings are safe when neither result escapes,
    // but they do not count as private names in either individual operation.
    let hidden: Vec<_> = split
        .moved
        .into_iter()
        .filter(|name| syntax.confined(name, range))
        .collect();
    if hidden.is_empty() {
        return None;
    }
    let (start, end) = whole_lines(subject.source, range, newlines)?;
    let mut op = Operation {
        start,
        end,
        inputs: split.inputs,
        outputs: split.outputs,
        hidden,
        ..Operation::default()
    };
    if matches!(effect, Effect::Append(_)) {
        op.appends_to = Some(owner.to_owned());
    } else {
        op.mutates.push(owner.to_owned());
    }
    Some(op)
}

pub(super) fn plan(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    let body = skip_docstring(body);
    if body.len() > 120 || !syntax.recursive.is_empty() {
        return None;
    }
    let mut loops = body
        .iter()
        .enumerate()
        .filter_map(|(i, stmt)| Some((i, stmt.as_for_stmt()?)));
    let (i, first) = loops.next()?;
    let (j, second) = loops.next()?;
    if loops.next().is_some()
        || [first, second]
            .iter()
            .any(|step| step.is_async || !step.orelse.is_empty())
    {
        return None;
    }
    let (start, a, b) = match &body[i + 1..j] {
        [] => {
            if let Some(list) = append::shared(body, i, first, second, syntax) {
                (i, Effect::Append(list), Effect::Append(list))
            } else {
                let start = i.checked_sub(2)?;
                let (owner, result) =
                    replace::linked(&body[start..i], first, second, &body[j + 1..])?;
                (
                    start,
                    Effect::Collect(owner, result),
                    Effect::Replace(owner),
                )
            }
        }
        [between] => {
            let (list, rows) = append::aligned(&body[..i], first, between, second, barriers)?;
            (i, Effect::Append(list), Effect::FillRows(rows))
        }
        _ => return None,
    };
    let top = &subject.flow.blocks.first()?.statements;
    let pair = body[start].range().cover(second.range());
    let check = |stmts, effect| operation(stmts, effect, pair, syntax, subject, barriers, newlines);
    Some(vec![check(&top[start..=i], a)?, check(&top[j..=j], b)?])
}
