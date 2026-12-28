//! Repeated loops modify records yielded by different owners. Each
//! loop is immediately followed by the same operation on its own owner.
use super::super::{mutation::has_write, sibling_split, whole_lines, Operation, Returns};
use super::{Roles, ScopeBarriers, Subject, Syntax};
use ruff_python_ast::{
    comparable::{ComparableExpr, ComparableStmt},
    helpers::{any_over_expr, is_dotted_name},
    visitor::transformer::Transformer,
    Expr, Stmt,
};
use ruff_text_size::Ranged;
use std::cell::Cell;

/// The stored value must depend on a read of the same record field.
fn reads_field(value: &Expr, item: &str, key: &Expr) -> bool {
    let key = ComparableExpr::from(key);
    let record = |obj: &Expr| matches!(obj, Expr::Name(n) if n.id == item);
    any_over_expr(value, |e| match e {
        Expr::Subscript(s) => record(&s.value) && ComparableExpr::from(s.slice.as_ref()) == key,
        Expr::Call(c) => {
            matches!(c.func.as_ref(), Expr::Attribute(m)
            if m.attr.as_str() == "get" && record(&m.value))
                && c.arguments
                    .args
                    .first()
                    .is_some_and(|k| ComparableExpr::from(k) == key)
        }
        _ => false,
    })
}

fn update(body: &[Stmt]) -> Option<(&str, &str)> {
    let [Stmt::For(step), Stmt::Expr(finish)] = body else {
        return None;
    };
    let [Stmt::Assign(write)] = step.body.as_slice() else {
        return None;
    };
    let [Expr::Subscript(field)] = write.targets.as_slice() else {
        return None;
    };
    let item = field.value.as_name_expr()?.id.as_str();
    let iter = step.iter.as_call_expr()?;
    let owner = iter
        .func
        .as_attribute_expr()?
        .value
        .as_name_expr()?
        .id
        .as_str();
    let call = finish.value.as_call_expr()?;
    let targets = match step.target.as_ref() {
        Expr::Name(_) => std::slice::from_ref(step.target.as_ref()),
        Expr::Tuple(t) => t.elts.as_slice(),
        _ => return None,
    };
    if step.is_async
        || !step.orelse.is_empty()
        || targets
            .iter()
            .any(|e| !matches!(e, Expr::Name(n) if n.id != owner))
        || !targets
            .iter()
            .any(|e| matches!(e, Expr::Name(n) if n.id == item))
        || !iter.arguments.args.iter().all(Expr::is_literal_expr)
        || iter
            .arguments
            .keywords
            .iter()
            .any(|k| k.arg.is_none() || !k.value.is_literal_expr())
        || !(field.slice.is_name_expr() || field.slice.is_literal_expr())
        || has_write(&write.value)
        || has_write(&finish.value)
        || !reads_field(&write.value, item, &field.slice)
        || !is_dotted_name(&call.func)
        || !call.arguments.keywords.is_empty()
        || !matches!(call.arguments.args.as_ref(), [Expr::Name(n)] if n.id == owner)
    {
        return None;
    }
    Some((owner, item))
}

fn site(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<(Vec<Stmt>, Operation)> {
    let (owner, item) = update(body)?;
    let range = body[0].range().cover(body[1].range());
    let statements = subject
        .flow
        .blocks
        .first()?
        .statements
        .windows(2)
        .find(|s| s[0].range.start() == range.start() && s[1].range.end() == range.end())?;
    let split = sibling_split(subject, statements, range)?;
    if split.returns != Returns::Never
        || split.awaits
        || split.raises
        || !split.outputs.is_empty()
        || !split.unset.is_empty()
        || split.updated.iter().any(|n| n != owner)
        || split.inputs.len() > 5
        || !split.moved.iter().any(|n| n == item)
        || barriers.excludes(&split)
    {
        return None;
    }
    let mut args = split.inputs;
    let position = args.iter().position(|n| n == owner)?;
    args[..=position].rotate_right(1);
    let roles = Roles {
        names: [owner, "", item],
        unsupported: Cell::new(false),
    };
    let mut normalized = body.to_vec();
    roles.visit_body(&mut normalized);
    if roles.unsupported.get() {
        return None;
    }
    let (start, end) = whole_lines(subject.source, range, newlines)?;
    let hidden = split
        .moved
        .into_iter()
        .filter(|n| {
            syntax.confined(n, range)
                && !subject
                    .flow
                    .parameters
                    .iter()
                    .any(|id| subject.flow.names[id] == *n)
        })
        .collect();
    Some((
        normalized,
        Operation {
            start,
            end,
            inputs: args,
            hidden,
            mutates: vec![owner.to_owned()],
            ..Operation::default()
        },
    ))
}

pub(in super::super) fn record_updates(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    if !syntax.recursive.is_empty() || body.len() > 120 {
        return None;
    }
    // Check every call site independently. Intervening statements still
    // run in place and can change an argument between calls.
    let candidates = body
        .windows(2)
        .filter(|w| matches!(w, [Stmt::For(_), Stmt::Expr(_)]));
    if candidates.clone().take(2).count() < 2 {
        return None;
    }
    let sites: Vec<_> = candidates
        .filter_map(|w| site(w, syntax, subject, barriers, newlines))
        .collect();
    for (index, (template, first)) in sites.iter().enumerate() {
        let mut group: Vec<_> = sites[index..]
            .iter()
            .filter(|(body, op)| {
                first.inputs[1..] == op.inputs[1..]
                    && template
                        .iter()
                        .map(ComparableStmt::from)
                        .eq(body.iter().map(ComparableStmt::from))
            })
            .map(|(_, op)| op.clone())
            .collect();
        if group.iter().any(|op| op.mutates != first.mutates) {
            for op in &mut group {
                op.reuse = Some(first.start);
            }
            return Some(group);
        }
    }
    None
}
