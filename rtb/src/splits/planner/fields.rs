//! Group assignments to the fields of one receiver.
use super::{assignment, inputs, mutation, related, siblings, Returns, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableExpr, helpers::any_over_body, Expr, Stmt};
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

/// A temporary may be computed directly or chosen by two alternatives.
fn temporary(stmt: &Stmt) -> Option<&str> {
    let Stmt::If(choice) = stmt else {
        return Some(assignment(stmt)?.0);
    };
    let ([first], [other]) = (choice.body.as_slice(), choice.elif_else_clauses.as_slice()) else {
        return None;
    };
    let [second] = other.body.as_slice() else {
        return None;
    };
    let name = assignment(first)?.0;
    (other.test.is_none() && assignment(second)?.0 == name).then_some(name)
}

/// Each temporary feeds the next store. All store paths start at the
/// result binding, including indexed access to its fields.
fn edits(stmt: &Stmt, result: &str, hidden: &[String]) -> Option<()> {
    let branch = stmt.as_if_stmt()?;
    if !branch.elif_else_clauses.is_empty() {
        return None;
    }
    let mut pending = None;
    for step in &branch.body {
        if let Some(local) = temporary(step) {
            if !hidden.iter().any(|n| n == local) || pending.replace(local).is_some() {
                return None;
            }
            continue;
        }
        let store = step.as_assign_stmt()?;
        let base = match store.targets.as_slice() {
            [Expr::Attribute(field)] => &field.value,
            [Expr::Subscript(slot)] => match slot.value.as_ref() {
                Expr::Attribute(field) => &field.value,
                _ => &slot.value,
            },
            _ => return None,
        };
        if base.as_name_expr()?.id != result
            || pending
                .take()
                .is_some_and(|n| !related::reads(&store.value, n))
        {
            return None;
        }
    }
    pending.is_none().then_some(())
}

/// A single unconditional replacement precedes all changes. Restrict it
/// to the function body so no enclosing handler can observe a partial
/// rebind. The call may return the same object or retain shared state.
pub(super) fn edits_replacement(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let [result] = split.outputs.as_slice() else {
        return false;
    };
    if split.updated != split.outputs || hidden.is_empty() || hidden != split.moved {
        return false;
    }
    let Some(run @ [first, changes @ ..]) = siblings(body, split) else {
        return false;
    };
    let Some((target, Expr::Call(call))) = assignment(first) else {
        return false;
    };
    target == result
        && first.is_assign_stmt()
        && matches!(call.arguments.args.as_ref(), [Expr::Name(n)] if n.id.as_str() == result)
        && call.arguments.keywords.is_empty()
        && receiver(&call.func).is_some_and(|base| !split.inputs.iter().any(|n| n == base))
        && changes.len() >= 2
        && changes.iter().all(|s| edits(s, result, hidden).is_some())
        && !any_over_body(run, mutation::writes)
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
