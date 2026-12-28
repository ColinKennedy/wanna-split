//! Operations that change one existing object without replacing its binding.
//! Some calls return a value while mutating the receiver, and a call on
//! a private alias can change a caller-owned field.
mod history;
pub(super) mod stream;

use super::{assignment, inputs, Dataflow, Returns, Split, Uses};
use ruff_python_ast::{
    comparable::ComparableExpr, helpers::any_over_expr, Arguments, CmpOp, Expr, Stmt, StmtIf,
    StmtWhile, UnaryOp,
};
use ruff_text_size::Ranged;
use std::collections::HashSet;

/// A call used as a value may also change a container, even through a
/// field or alias. Calls on the intended receiver are checked separately.
pub(super) fn changes_container(expr: &Expr) -> bool {
    let Some(method) = expr
        .as_call_expr()
        .and_then(|call| call.func.as_attribute_expr())
    else {
        return false;
    };
    matches!(
        method.attr.as_str(),
        "add"
            | "append"
            | "appendleft"
            | "clear"
            | "difference_update"
            | "discard"
            | "extend"
            | "extendleft"
            | "insert"
            | "intersection_update"
            | "pop"
            | "popitem"
            | "popleft"
            | "remove"
            | "reverse"
            | "rotate"
            | "setdefault"
            | "sort"
            | "symmetric_difference_update"
            | "update"
            | "__delitem__"
            | "__setitem__"
    )
}

/// Check a value or condition that must not perform another write.
/// Include nested calls, such as a default popped inside a reader call.
pub(super) fn has_write(expr: &Expr) -> bool {
    any_over_expr(expr, writes)
}

/// A write within an expression, including a call used as a value.
pub(super) fn writes(expr: &Expr) -> bool {
    expr.is_named_expr() || changes_container(expr)
}

pub(super) fn target(
    body: &[Stmt],
    split: &Split,
    hidden: &[String],
    flow: &Dataflow,
    uses: &[Uses],
) -> Option<String> {
    if split.returns != Returns::Never
        || !split.outputs.is_empty()
        || hidden.len() < 2
        || hidden != split.moved
        || !(1..=3).contains(&split.inputs.len())
        || uses.iter().any(|u| {
            !u.deleted.is_empty()
                || u.written
                    .iter()
                    .any(|id| split.inputs.contains(&flow.names[id]))
        })
    {
        return None;
    }

    let range = split.range;
    let index = body.partition_point(|s| s.end() <= range.start());
    let (outer, after) = body[index..].split_first()?;
    let owner = match outer {
        Stmt::With(context) if !context.is_async && context.items.len() == 1 => {
            // Only a complete suffix of this suite. The caller still owns
            // acquisition, the preceding updates and release.
            let start = context.body.partition_point(|s| s.end() <= range.start());
            let suffix = &context.body[start..];
            if start == 0
                || suffix.first()?.start() != range.start()
                || suffix.last()?.end() != range.end()
            {
                return None;
            }
            history::owner(suffix, &split.inputs)?
        }
        _ => {
            let [owner] = split.updated.as_slice() else {
                return None;
            };
            if !after.iter().any(|s| !s.is_return_stmt()) {
                return None;
            }
            match outer {
                Stmt::While(step) if step.range() == range && split.inputs.len() == 2 => {
                    let reader = split.inputs.iter().find(|name| *name != owner)?;
                    entries(step, reader, owner, hidden)?;
                }
                Stmt::If(guard)
                    if split.inputs.len() == 1
                        && guard.elif_else_clauses.is_empty()
                        && guard.test.as_name_expr()?.id.as_str() == owner
                        && guard.body.first()?.start() == range.start()
                        && guard.body.last()?.end() == range.end() =>
                {
                    normalize(&guard.body, owner)?;
                }
                _ => return None,
            }
            owner
        }
    };
    (split.inputs.iter().any(|name| name == owner)
        && split.updated.iter().all(|name| name == owner))
    .then(|| owner.to_owned())
}

fn reads(value: &Expr, name: &str) -> bool {
    inputs(value).any(|n| n == name)
}

fn attribute(value: &Expr) -> Option<(&str, &str)> {
    let field = value.as_attribute_expr()?;
    Some((field.value.as_name_expr()?.id.as_str(), field.attr.as_str()))
}

pub(super) fn method(value: &Expr) -> Option<(&str, &str, &Arguments)> {
    let call = value.as_call_expr()?;
    let (object, name) = attribute(&call.func)?;
    Some((object, name, &call.arguments))
}

fn branch(stmt: &Stmt) -> Option<&StmtIf> {
    let node = stmt.as_if_stmt()?;
    (node.elif_else_clauses.is_empty() && !has_write(&node.test)).then_some(node)
}

fn append(stmt: &Stmt) -> Option<(&Expr, &Expr)> {
    let call = stmt.as_expr_stmt()?.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let [value] = call.arguments.args.as_ref() else {
        return None;
    };
    (method.attr.as_str() == "append"
        && call.arguments.keywords.is_empty()
        && !value.is_starred_expr()
        && !has_write(value))
    .then_some((&method.value, value))
}

/// Each read takes the destination and depends on the previous read. The
/// only effect outside those calls publishes all the parts on that object.
fn entries(step: &StmtWhile, reader: &str, owner: &str, hidden: &[String]) -> Option<()> {
    let test = match step.test.as_ref() {
        Expr::UnaryOp(op) if op.op == UnaryOp::Not => &op.operand,
        test => test,
    };
    let (store, producers) = step.body.split_last()?;
    let (field, record) = append(store)?;
    let parts = &record.as_tuple_expr()?.elts;
    if !step.orelse.is_empty()
        || has_write(test)
        || method(test)?.0 != reader
        || attribute(field)?.0 != owner
        || parts.len() != hidden.len()
        || producers.len() != parts.len()
    {
        return None;
    }
    let mut prior = None;
    for (stmt, part) in producers.iter().zip(parts) {
        let (name, value) = assignment(stmt)?;
        let (object, _, args) = method(value)?;
        let takes = |input: &str| {
            args.args
                .iter()
                .any(|arg| matches!(arg, Expr::Name(n) if n.id == input))
        };
        if object != reader
            || has_write(value)
            || !takes(owner)
            || prior.is_some_and(|previous| !takes(previous))
            || part.as_name_expr()?.id != name
        {
            return None;
        }
        prior = Some(name);
    }
    Some(())
}

fn keyed_store<'a>(stmt: &'a Stmt, owner: &str) -> Option<(&'a Expr, &'a Expr)> {
    let assign = stmt.as_assign_stmt()?;
    let [Expr::Subscript(target)] = assign.targets.as_slice() else {
        return None;
    };
    (target.value.as_name_expr()?.id == owner
        && !has_write(&assign.value)
        && !reads(&assign.value, owner))
    .then_some((&target.slice, &assign.value))
}

/// A raising guard can own local calculations, but only those that
/// contribute to its diagnostic.
fn validation(stmt: &Stmt, schema: &str, key: &str, owner: &str) -> Option<()> {
    let check = branch(stmt)?;
    let [details @ .., Stmt::Raise(failure)] = check.body.as_slice() else {
        return None;
    };
    if !reads(&check.test, schema) || !reads(&check.test, key) || reads(&check.test, owner) {
        return None;
    }
    let exception = failure.exc.as_deref()?;
    let mut needed: HashSet<_> = inputs(exception).collect();
    for stmt in details.iter().rev() {
        let (name, value) = assignment(stmt)?;
        if !needed.remove(name) || has_write(value) {
            return None;
        }
        needed.extend(inputs(value));
    }
    (!needed.contains(owner) && !has_write(exception) && failure.cause.is_none()).then_some(())
}

/// A table checks each key before its value is converted in place. Then
/// guarded key replacements consume values popped from that same mapping.
fn normalize(body: &[Stmt], owner: &str) -> Option<()> {
    let [setup, Stmt::For(step), replacements @ ..] = body else {
        return None;
    };
    let (schema, table) = assignment(setup)?;
    let (iterable, operation, args) = method(&step.iter)?;
    let [Expr::Name(key), Expr::Name(item)] = step.target.as_tuple_expr()?.elts.as_slice() else {
        return None;
    };
    let (last, checks) = step.body.split_last()?;
    if !table.is_dict_expr()
        || reads(table, owner)
        || has_write(table)
        || step.is_async
        || !step.orelse.is_empty()
        || !args.is_empty()
        || operation != "items"
        || iterable != owner
        || key.id == item.id
        || key.id == schema
        || item.id == schema
        || checks.is_empty()
        || replacements.is_empty()
    {
        return None;
    }
    for check in checks {
        validation(check, schema, key.id.as_str(), owner)?;
    }
    let update = branch(last)?;
    let [store] = update.body.as_slice() else {
        return None;
    };
    let (index, replacement) = keyed_store(store, owner)?;
    if index.as_name_expr()?.id != key.id
        || !reads(replacement, item.id.as_str())
        || !reads(&update.test, item.id.as_str())
        || reads(&update.test, owner)
    {
        return None;
    }
    for stmt in replacements {
        let check = branch(stmt)?;
        let test = check.test.as_compare_expr()?;
        let ([CmpOp::In], [Expr::Name(mapping)]) = (test.ops.as_ref(), test.comparators.as_ref())
        else {
            return None;
        };
        let [take, put] = check.body.as_slice() else {
            return None;
        };
        let (local, value) = assignment(take)?;
        let (object, operation, args) = method(value)?;
        let [argument] = args.args.as_ref() else {
            return None;
        };
        let (key, result) = keyed_store(put, owner)?;
        if mapping.id != owner
            || object != owner
            || operation != "pop"
            || !args.keywords.is_empty()
            || !test.left.is_literal_expr()
            || !key.is_literal_expr()
            || ComparableExpr::from(argument) != ComparableExpr::from(test.left.as_ref())
            || !reads(result, local)
        {
            return None;
        }
    }
    Some(())
}
