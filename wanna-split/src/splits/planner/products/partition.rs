//! A mapping can be split into a remainder and a new mapping of selected
//! entries. The original argument may be the remainder, so expose its edits.
use super::{assignment, reads, writes, CmpOp, Expr, Split, Stmt};
use ruff_python_ast::{helpers::any_over_body, ExprLambda};
use std::collections::HashSet;

/// The callback stays in the caller. It only needs one returned binding.
pub(in crate::splits::planner) fn capture(lambda: &ExprLambda) -> Option<&str> {
    let params = lambda.parameters.as_ref()?;
    let [param] = params.args.as_slice() else {
        return None;
    };
    let call = lambda.body.as_call_expr()?;
    let [Expr::Name(arg)] = call.arguments.args.as_ref() else {
        return None;
    };
    let receiver = call.func.as_attribute_expr()?.value.as_name_expr()?;
    (params.len() == 1
        && param.default().is_none()
        && receiver.id == param.name().as_str()
        && receiver.id != arg.id
        && call.arguments.keywords.is_empty())
    .then_some(arg.id.as_str())
}

fn present(stmt: &Stmt) -> Option<(&str, &Stmt)> {
    let branch = stmt.as_if_stmt()?;
    let test = branch.test.as_compare_expr()?;
    let [action] = branch.body.as_slice() else {
        return None;
    };
    (test.ops.as_ref() == [CmpOp::IsNot]
        && matches!(test.comparators.as_ref(), [Expr::NoneLiteral(_)])
        && branch.elif_else_clauses.is_empty())
    .then_some((test.left.as_name_expr()?.id.as_str(), action))
}

fn selected(stmt: &Stmt) -> Option<(&str, &str)> {
    if let Some((mapping, Expr::Name(input))) = assignment(stmt) {
        return Some((mapping, input.id.as_str()));
    }
    let choice = stmt.as_if_stmt()?;
    let [alias] = choice.body.as_slice() else {
        return None;
    };
    let (mapping, Expr::Name(input)) = assignment(alias)? else {
        return None;
    };
    let [build, reject] = choice.elif_else_clauses.as_slice() else {
        return None;
    };
    let [create] = build.body.as_slice() else {
        return None;
    };
    let (name, Expr::DictComp(comp)) = assignment(create)? else {
        return None;
    };
    let [clause] = comp.generators.as_slice() else {
        return None;
    };
    let errors = match reject.body.as_slice() {
        [Stmt::Raise(_)] => true,
        [text, Stmt::Raise(error)] => {
            let (msg, value) = assignment(text)?;
            value.is_string_literal_expr() && reads(error.exc.as_deref()?, msg)
        }
        _ => false,
    };
    let source = input.id.as_str();
    (mapping == name
        && reads(&choice.test, source)
        && reads(build.test.as_ref()?, source)
        && clause.iter.as_name_expr()?.id == source
        && reject.test.is_none()
        && errors
        && !any_over_body(std::slice::from_ref(stmt), writes))
    .then_some((mapping, source))
}

pub(super) fn mapping(
    inside: &[Stmt],
    after: &[Stmt],
    split: &Split,
) -> Option<([String; 2], String)> {
    let (select, rest) = inside.split_first()?;
    let (remainder, source) = selected(select)?;
    let (pops, [init, defaults, inserts @ ..]) =
        rest.split_at(rest.partition_point(|s| matches!(assignment(s), Some((_, Expr::Call(_))))))
    else {
        return None;
    };
    let (output, Expr::Dict(empty)) = assignment(init)? else {
        return None;
    };
    let (provided, action) = present(defaults)?;
    let update = action.as_expr_stmt()?.value.as_call_expr()?;
    let target = update.func.as_attribute_expr()?;
    if split.inputs.len() != 2
        || !split.inputs.iter().all(|n| n == source || n == provided)
        || !empty.items.is_empty()
        || target.attr.as_str() != "update"
        || target.value.as_name_expr()?.id != output
        || !update.arguments.keywords.is_empty()
        || !matches!(update.arguments.args.as_ref(), [Expr::Name(n)] if n.id == provided)
        || pops.len() < 2
        || pops.len() != inserts.len()
    {
        return None;
    }
    let mut keys = HashSet::new();
    let mut values = HashSet::new();
    for (take, put) in pops.iter().zip(inserts) {
        let (value, Expr::Call(pop)) = assignment(take)? else {
            return None;
        };
        let method = pop.func.as_attribute_expr()?;
        let [Expr::StringLiteral(key), Expr::NoneLiteral(_)] = pop.arguments.args.as_ref() else {
            return None;
        };
        let (tested, action) = present(put)?;
        let store = action.as_assign_stmt()?;
        let [Expr::Subscript(slot)] = store.targets.as_slice() else {
            return None;
        };
        if method.attr.as_str() != "pop"
            || method.value.as_name_expr()?.id != remainder
            || !pop.arguments.keywords.is_empty()
            || !keys.insert(key.value.to_str())
            || !values.insert(value)
            || !split.moved.iter().any(|n| n == value)
            || tested != value
            || store.value.as_name_expr()?.id != value
            || slot.value.as_name_expr()?.id != output
            || slot.slice.as_string_literal_expr()?.value.to_str() != key.value.to_str()
        {
            return None;
        }
    }
    let (_, Expr::Call(use_result)) = assignment(after.first()?)? else {
        return None;
    };
    use_result
        .arguments
        .args
        .iter()
        .any(|arg| arg.as_lambda_expr().and_then(capture) == Some(output))
        .then(|| ([remainder.to_owned(), output.to_owned()], source.to_owned()))
}
