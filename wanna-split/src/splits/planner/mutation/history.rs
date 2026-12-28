//! A bounded history belongs to its owner even when the local reference
//! and the removal method are the only names used to update it.
use super::{append, assignment, attribute, branch, changes_container, method};
use ruff_python_ast::{BoolOp, Expr, Stmt, StmtWhile};

/// The measurement supplies both a cutoff for older entries and part of
/// the new entry. The caller supplies the value that controls insertion.
pub(super) fn owner<'a>(body: &'a [Stmt], arguments: &[String]) -> Option<&'a str> {
    let [measure, bound, lookup, rest @ ..] = body else {
        return None;
    };
    let (now, source) = assignment(measure)?;
    let (clock, _, args) = method(source)?;
    let (limit, Expr::BinOp(cutoff)) = assignment(bound)? else {
        return None;
    };
    let (collection, field) = assignment(lookup)?;
    let (owner, _) = attribute(field)?;
    if !args.is_empty()
        || changes_container(source)
        || !arguments.iter().any(|n| n == clock)
        || cutoff.left.as_name_expr()?.id != now
        || attribute(&cutoff.right)?.0 != clock
    {
        return None;
    }

    let (aliases, actions) = rest.split_at(rest.iter().position(Stmt::is_while_stmt)?);
    let [Stmt::While(trim), add, tail @ ..] = actions else {
        return None;
    };
    removes_expired(trim, aliases, collection, limit)?;
    let add = branch(add)?;
    let [store] = add.body.as_slice() else {
        return None;
    };
    let (destination, sample) = append(store)?;
    let delta = arguments
        .iter()
        .find(|name| *name != owner && *name != clock)?;
    let parts = match sample {
        Expr::Call(call) if call.func.is_name_expr() && call.arguments.keywords.is_empty() => {
            call.arguments.args.as_ref()
        }
        Expr::Tuple(pair) => pair.elts.as_slice(),
        _ => return None,
    };
    let [Expr::Name(a), Expr::Name(b)] = parts else {
        return None;
    };
    let values = [a.id.as_str(), b.id.as_str()];
    let condition = match add.test.as_ref() {
        Expr::Compare(test) if test.comparators.iter().all(Expr::is_literal_expr) => &test.left,
        test => test,
    };
    if destination.as_name_expr()?.id != collection
        || condition.as_name_expr()?.id.as_str() != delta
        || !values.contains(&now)
        || !values.contains(&delta.as_str())
    {
        return None;
    }
    match tail {
        [] => {}
        [finish] => completes(finish, owner)?,
        _ => return None,
    }
    Some(owner)
}

fn removes_expired(
    step: &StmtWhile,
    aliases: &[Stmt],
    collection: &str,
    limit: &str,
) -> Option<()> {
    let test = step.test.as_bool_op_expr()?;
    let [Expr::Name(nonempty), Expr::Compare(check)] = test.values.as_slice() else {
        return None;
    };
    let [Expr::Name(bound)] = check.comparators.as_ref() else {
        return None;
    };
    let item = match check.left.as_ref() {
        Expr::Attribute(field) => &field.value,
        item => item,
    }
    .as_subscript_expr()?;
    let [Stmt::Expr(remove)] = step.body.as_slice() else {
        return None;
    };
    let call = remove.value.as_call_expr()?;
    let source = match aliases {
        [] => &call.func,
        [bind] => {
            let (name, value) = assignment(bind)?;
            if call.func.as_name_expr()?.id != name {
                return None;
            }
            value
        }
        _ => return None,
    };
    (step.orelse.is_empty()
        && test.op == BoolOp::And
        && nonempty.id == collection
        && item.value.as_name_expr()?.id == collection
        && item.slice.is_literal_expr()
        && bound.id == limit
        && call.arguments.is_empty()
        && attribute(source)? == (collection, "popleft"))
        .then_some(())
}

/// Completion may occur without a new sample. Keep this independent
/// transition only if it checks and updates fields of the same owner.
fn completes(stmt: &Stmt, owner: &str) -> Option<()> {
    let finish = branch(stmt)?;
    let [Stmt::Assign(write)] = finish.body.as_slice() else {
        return None;
    };
    let [target] = write.targets.as_slice() else {
        return None;
    };
    let (object, field) = attribute(target)?;
    let tests = finish.test.as_bool_op_expr()?;
    if object != owner || attribute(&write.value)?.0 != owner || tests.op != BoolOp::And {
        return None;
    }
    let mut checked = false;
    for test in &tests.values {
        let comparison = test.as_compare_expr()?;
        let (object, name) = attribute(&comparison.left)?;
        if object != owner
            || comparison.comparators.iter().any(|other| {
                !other.is_literal_expr() && attribute(other).is_none_or(|(base, _)| base != owner)
            })
        {
            return None;
        }
        checked |= name == field;
    }
    checked.then_some(())
}
