//! Classify records, replacing some in place and retaining the rest in
//! a new index. A second pass uses that index to finish related records.
use super::super::{assignment, inputs, mutation::changes_container};
use ruff_python_ast::{
    comparable::ComparableExpr,
    helpers::{any_over_body, any_over_expr},
    CmpOp, Expr, Stmt, StmtFor,
};
use ruff_text_size::Ranged;

fn same(a: &Expr, b: &Expr) -> bool {
    ComparableExpr::from(a) == ComparableExpr::from(b)
}

fn field(expr: &Expr) -> Option<(&str, &str)> {
    let entry = expr.as_subscript_expr()?;
    Some((
        entry.value.as_name_expr()?.id.as_str(),
        entry.slice.as_string_literal_expr()?.value.to_str(),
    ))
}

fn method<'a>(expr: &'a Expr, name: &str) -> Option<(&'a Expr, &'a [Expr])> {
    let call = expr.as_call_expr()?;
    let attr = call.func.as_attribute_expr()?;
    (attr.attr.as_str() == name && call.arguments.keywords.is_empty())
        .then_some((&attr.value, &call.arguments.args))
}

/// An entry may save a field across replacement. Require the original
/// key, receiver and value in the restoring assignment.
fn replacement<'a>(body: &'a [Stmt], record: &str) -> Option<&'a Expr> {
    let (clear, update) = match body {
        [a, b] => (a, b),
        [save, a, b, Stmt::Assign(restore)] => {
            let (name, value) = assignment(save)?;
            let (object, [key]) = method(value, "pop")? else {
                return None;
            };
            let [Expr::Subscript(target)] = restore.targets.as_slice() else {
                return None;
            };
            if object.as_name_expr()?.id != record
                || !key.is_string_literal_expr()
                || target.value.as_name_expr()?.id != record
                || !same(&target.slice, key)
                || restore.value.as_name_expr()?.id != name
            {
                return None;
            }
            (a, b)
        }
        _ => return None,
    };
    let (a, []) = method(&clear.as_expr_stmt()?.value, "clear")? else {
        return None;
    };
    let (b, [value]) = method(&update.as_expr_stmt()?.value, "update")? else {
        return None;
    };
    (a.as_name_expr()?.id == record && b.as_name_expr()?.id == record).then_some(value)
}

fn collect(setup: &[Stmt], step: &StmtFor, result: &str) -> Option<()> {
    let [_, select] = setup else { return None };
    let (keys, Expr::SetComp(filtered)) = assignment(select)? else {
        return None;
    };
    let [source] = filtered.generators.as_slice() else {
        return None;
    };
    let [Expr::Name(key), Expr::Name(record)] = step.target.as_tuple_expr()?.elts.as_slice() else {
        return None;
    };
    let [Stmt::If(rule)] = step.body.as_slice() else {
        return None;
    };
    let ([Stmt::If(choice)], [fallback]) =
        (rule.body.as_slice(), rule.elif_else_clauses.as_slice())
    else {
        return None;
    };
    let [Stmt::Assign(save)] = fallback.body.as_slice() else {
        return None;
    };
    let [Expr::Subscript(slot)] = save.targets.as_slice() else {
        return None;
    };
    let reads = |name: &str| inputs(&save.value).any(|n| n == name);
    if source.is_async
        || source.ifs.is_empty()
        || !same(&source.iter, &step.iter)
        || !same(&source.target, &step.target)
        || filtered.elt.as_name_expr()?.id != key.id
        || fallback.test.is_some()
        || slot.value.as_name_expr()?.id != result
        || slot.slice.as_name_expr()?.id != key.id
        || !save.value.is_call_expr()
        || !reads(keys)
        || !reads(key.id.as_str())
        || any_over_body(setup, |e| e.is_named_expr() || changes_container(e))
        || any_over_expr(&save.value, changes_container)
    {
        return None;
    }
    // Only the outer test may bind a value. It must classify this record
    // and the inner choice must dispatch on the classification.
    let mut bound = false;
    if any_over_body(&step.body, |expr| {
        let Expr::Named(binding) = expr else {
            return false;
        };
        std::mem::replace(&mut bound, true)
            || !rule.test.range().contains_range(binding.range())
            || !inputs(&binding.value).any(|n| n == record.id.as_str())
            || !binding
                .target
                .as_name_expr()
                .is_some_and(|name| inputs(&choice.test).any(|n| n == name.id.as_str()))
    }) || any_over_expr(&rule.test, changes_container)
        || any_over_expr(&choice.test, changes_container)
        || choice.elif_else_clauses.iter().any(|c| {
            c.test
                .as_ref()
                .is_some_and(|e| any_over_expr(e, changes_container))
        })
    {
        return None;
    }
    let alternatives = std::iter::once(choice.body.as_slice())
        .chain(choice.elif_else_clauses.iter().map(|c| c.body.as_slice()));
    for branch in alternatives {
        if !same(replacement(branch, record.id.as_str())?, &save.value) {
            return None;
        }
    }
    Some(())
}

fn apply(step: &StmtFor, result: &str) -> Option<()> {
    let record = step.target.as_name_expr()?.id.as_str();
    let [read, Stmt::If(skip), compute, changes @ ..] = step.body.as_slice() else {
        return None;
    };
    let (marker, value) = assignment(read)?;
    let (fields, [key, Expr::NoneLiteral(_)]) = method(value, "pop")? else {
        return None;
    };
    let test = skip.test.as_compare_expr()?;
    let (updated, value) = assignment(compute)?;
    let reads = |name: &str| inputs(value).any(|n| n == name);
    (field(fields)?.0 == record
        && key.is_string_literal_expr()
        && test.left.as_name_expr()?.id == marker
        && test.ops.as_ref() == [CmpOp::Is]
        && matches!(test.comparators.as_ref(), [Expr::NoneLiteral(_)])
        && matches!(skip.body.as_slice(), [Stmt::Continue(_)])
        && skip.elif_else_clauses.is_empty()
        && value.is_call_expr()
        && reads(record)
        && reads(marker)
        && reads(result)
        && !any_over_body(&step.body, Expr::is_named_expr)
        && !any_over_expr(value, changes_container)
        && replacement(changes, record)?.as_name_expr()?.id == updated)
        .then_some(())
}

pub(super) fn linked<'a>(
    setup: &'a [Stmt],
    first: &'a StmtFor,
    second: &StmtFor,
    after: &[Stmt],
) -> Option<(&'a str, &'a str)> {
    let (result, Expr::Dict(empty)) = assignment(setup.first()?)? else {
        return None;
    };
    let (values, []) = method(&first.iter, "items")? else {
        return None;
    };
    let (owner, key) = field(values)?;
    let (other, other_key) = field(&second.iter)?;
    let test = &after.first()?.as_if_stmt()?.test;
    if owner != other
        || key == other_key
        || !empty.items.is_empty()
        || test.as_name_expr()?.id != result
        || [first, second].iter().any(|step| {
            any_over_body(&step.body, |expr| {
                matches!(expr, Expr::Name(n) if !n.ctx.is_load() &&
              any_over_expr(&step.target, |target| matches!(target, Expr::Name(t) if t.id == n.id)))
            })
        })
    {
        return None;
    }
    collect(setup, first, result)?;
    apply(second, result)?;
    Some((owner, result))
}
