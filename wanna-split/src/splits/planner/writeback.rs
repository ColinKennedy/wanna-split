//! Keep a write and its temporary change of receiver state together.
use super::{assignment, inputs, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{Expr, Stmt};
use ruff_text_size::Ranged;

/// A standalone call on one receiver, with one positional argument.
fn action(stmt: &Stmt) -> Option<(&str, &str, &Expr)> {
    let Stmt::Expr(expr) = stmt else { return None };
    let call = expr.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let [argument] = call.arguments.args.as_ref() else {
        return None;
    };
    (call.arguments.keywords.is_empty() && !has_assignment(argument)).then_some((
        method.value.as_name_expr()?.id.as_str(),
        method.attr.as_str(),
        argument,
    ))
}

/// The caller changes a record before publishing it. Any optional setup
/// belongs with the acquisition only when it takes the acquisition's owner.
pub(super) fn publishes(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    if hidden.len() != 2 || !split.updated.is_empty() {
        return false;
    }
    let [before @ .., acquire, save, enter, write, restore] = body else {
        return false;
    };
    let (Some((object, lookup)), Some((state, read))) = (assignment(acquire), assignment(save))
    else {
        return false;
    };
    let method = |value: &Expr| {
        value
            .as_call_expr()
            .is_some_and(|c| c.func.is_attribute_expr())
    };
    if restore.end() != split.range.end()
        || !method(lookup)
        || !method(read)
        || has_assignment(lookup)
        || has_assignment(read)
        || !hidden.iter().all(|n| n == object || n == state)
    {
        return false;
    }
    let (Some(lookup_call), Some(getter)) = (lookup.as_call_expr(), read.as_call_expr()) else {
        return false;
    };
    let Some(owner) = lookup_call
        .func
        .as_attribute_expr()
        .and_then(|a| a.value.as_name_expr())
    else {
        return false;
    };
    if !getter.arguments.is_empty()
        || !matches!(getter.func.as_ref(), Expr::Attribute(a) if matches!(a.value.as_ref(), Expr::Name(n) if n.id.as_str() == object))
    {
        return false;
    }
    let (Some((a, setter, temp)), Some((b, operation, value)), Some((c, reset, Expr::Name(old)))) =
        (action(enter), action(write), action(restore))
    else {
        return false;
    };
    if [a, b, c] != [object; 3]
        || setter != reset
        || setter == operation
        || !temp.is_literal_expr()
        || old.id.as_str() != state
    {
        return false;
    }
    let (prior, start) = match before.split_last() {
        Some((last, earlier)) if action(last).is_some() => {
            let setup = matches!(action(last), Some((receiver, _, Expr::Name(n)))
                if n.id == owner.id && inputs(lookup).any(|name| name == receiver));
            (earlier, if setup { last.start() } else { acquire.start() })
        }
        _ => (before, acquire.start()),
    };
    let Some(Stmt::Assign(update)) = prior.last() else {
        return false;
    };
    let [Expr::Subscript(field)] = update.targets.as_slice() else {
        return false;
    };
    start == split.range.start()
        && matches!(field.value.as_ref(), Expr::Name(record)
            if record.id != owner.id
                && split.inputs.iter().any(|n| n == record.id.as_str())
                && inputs(value).any(|n| n == record.id.as_str()))
}
