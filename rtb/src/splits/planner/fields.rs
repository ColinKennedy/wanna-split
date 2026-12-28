//! Unpacking a value and publishing its parts can be one operation.
use super::{inputs, Returns, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableExpr, Expr, Stmt};
use ruff_text_size::Ranged;
use std::collections::HashSet;

/// Require another operation in the caller. A guard, receiver alias or
/// forwarding return alone would only wrap the field assignments.
fn separate_work(stmt: &Stmt) -> bool {
    match stmt {
        Stmt::Expr(s) => s.value.is_call_expr(),
        Stmt::Assign(a) => a.value.is_call_expr(),
        Stmt::Return(r) => r.value.as_deref().is_some_and(Expr::is_call_expr),
        Stmt::If(b) => !matches!(b.body.as_slice(), [Stmt::Raise(_) | Stmt::Return(_)]),
        Stmt::For(_) | Stmt::Try(_) | Stmt::While(_) => true,
        _ => false,
    }
}

/// Follow a fixed attribute path back to an incoming receiver. Even with
/// the same path on every store, each lookup must run in its original place.
fn receiver(mut value: &Expr) -> Option<&str> {
    while let Expr::Attribute(attr) = value {
        value = &attr.value;
    }
    Some(value.as_name_expr()?.id.as_str())
}

pub(super) fn cohesive(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    if hidden.len() < 2
        || !split.outputs.is_empty()
        || split.returns != Returns::Never
        || split.inputs.len() > 3
    {
        return false;
    }
    let range = split.range;
    let (before, rest) = body.split_at(body.partition_point(|s| s.end() <= range.start()));
    let (inside, after) = rest.split_at(rest.partition_point(|s| s.end() <= range.end()));
    let [Stmt::Assign(unpack), stores @ ..] = inside else {
        return false;
    };
    let [Expr::Tuple(parts)] = unpack.targets.as_slice() else {
        return false;
    };
    let names: HashSet<_> = hidden.iter().map(String::as_str).collect();
    if unpack.start() != range.start()
        || !unpack.value.is_call_expr()
        || has_assignment(&unpack.value)
        || parts.elts.len() != names.len()
        || !parts
            .elts
            .iter()
            .all(|part| matches!(part, Expr::Name(n) if names.contains(n.id.as_str())))
        || stores.len() < 3
        || !before.iter().chain(after).any(separate_work)
    {
        return false;
    }

    let mut path = None;
    let mut fields = HashSet::new();
    let mut used = HashSet::new();
    let mut combined = false;
    for store in stores {
        let Stmt::Assign(a) = store else { return false };
        let [Expr::Attribute(field)] = a.targets.as_slice() else {
            return false;
        };
        let Some(base) = receiver(&field.value) else {
            return false;
        };
        let target = ComparableExpr::from(field.value.as_ref());
        if !split.inputs.iter().any(|n| n == base)
            || split.updated.iter().any(|n| n != base)
            || path.as_ref().is_some_and(|p| p != &target)
            || !fields.insert(field.attr.as_str())
            || has_assignment(&a.value)
        {
            return false;
        }
        path = Some(target);
        // inputs() yields distinct reads, so x + x is still a single part.
        let mut reads = inputs(&a.value).filter(|n| names.contains(n));
        let Some(first) = reads.next() else {
            return false;
        };
        used.insert(first);
        for other in reads {
            combined = true;
            used.insert(other);
        }
    }
    combined && used == names
}
