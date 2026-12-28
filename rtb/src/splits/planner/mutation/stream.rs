//! Keep acquisition, repeated reads and the ordered use of each chunk
//! together. The caller still owns both consumers and the outer resource.
use super::{assignment, branch, method, Expr, Returns, Split, Stmt, UnaryOp};
use crate::functions::skip_docstring;
use ruff_text_size::Ranged;

/// A suppressed failure in a preceding context can bypass a binding.
/// Only count direct assignments that dominate the proposed call.
fn initialized(before: &[Stmt], name: &str) -> bool {
    before
        .iter()
        .any(|s| assignment(s).is_some_and(|(n, _)| n == name))
}

fn consumer<'a>(stmt: &'a Stmt, chunk: &str) -> Option<(&'a str, &'a str)> {
    let (receiver, action, args) = method(&stmt.as_expr_stmt()?.value)?;
    let [Expr::Name(input)] = args.args.as_ref() else {
        return None;
    };
    (args.keywords.is_empty() && input.id == chunk).then_some((receiver, action))
}

pub(in super::super) fn consumers(
    body: &[Stmt],
    split: &Split,
    hidden: &[String],
) -> Option<Vec<String>> {
    if split.updated.len() != 2
        || split.inputs.len() != 3
        || !split.outputs.is_empty()
        || split.returns != Returns::Never
        || split.raises
        || hidden != split.moved
    {
        return None;
    }
    let Stmt::With(outer) = skip_docstring(body).first()? else {
        return None;
    };
    let [resource] = outer.items.as_slice() else {
        return None;
    };
    let path = resource.optional_vars.as_ref()?.as_name_expr()?.id.as_str();
    let position = outer
        .body
        .partition_point(|s| s.end() <= split.range.start());
    let (before, rest) = outer.body.split_at(position);
    let [init, Stmt::With(open), _, ..] = rest else {
        return None;
    };
    let (size, amount) = assignment(init)?;
    let [file] = open.items.as_slice() else {
        return None;
    };
    let handle = file.optional_vars.as_ref()?.as_name_expr()?.id.as_str();
    let (source, _, options) = method(&file.context_expr)?;
    let [Stmt::While(step)] = open.body.as_slice() else {
        return None;
    };
    let [get, empty, conditional, always] = step.body.as_slice() else {
        return None;
    };
    let (chunk, read) = assignment(get)?;
    let (reader, _, args) = method(read)?;
    let stop = branch(empty)?;
    let test = stop.test.as_unary_op_expr()?;
    let guard = branch(conditional)?;
    let [send] = guard.body.as_slice() else {
        return None;
    };
    let (optional, action) = consumer(send, chunk)?;
    let (required, other) = consumer(always, chunk)?;
    if init.start() != split.range.start()
        || open.end() != split.range.end()
        || outer.is_async
        || open.is_async
        || !amount.is_number_literal_expr()
        || source != path
        || super::changes_container(&file.context_expr)
        || super::changes_container(read)
        || !options.args.iter().all(Expr::is_literal_expr)
        || !options.keywords.is_empty()
        || reader != handle
        || !matches!(step.test.as_ref(), Expr::BooleanLiteral(v) if v.value)
        || !step.orelse.is_empty()
        || !args.keywords.is_empty()
        || !matches!(args.args.as_ref(), [Expr::Name(n)] if n.id == size)
        || test.op != UnaryOp::Not
        || test.operand.as_name_expr()?.id != chunk
        || !matches!(stop.body.as_slice(), [Stmt::Break(_)])
        || guard.test.as_name_expr()?.id != optional
        || optional == required
        || action != other
        || ![size, handle, chunk]
            .iter()
            .all(|name| hidden.iter().any(|n| n == name))
        || ![optional, required]
            .iter()
            .all(|name| initialized(before, name) && split.updated.iter().any(|n| n == name))
        || !before.iter().all(|s| {
            assignment(s).is_some()
                || matches!(s,
            Stmt::With(w) if w.items.iter().all(|i| i.optional_vars.is_none())
                && w.body.iter().all(|work| assignment(work).is_some()))
        })
    {
        return None;
    }
    Some(vec![optional.to_owned(), required.to_owned()])
}
