//! Keep resource acquisition, reads and their ordered use together.
use super::super::{inputs, scope::ScopeBarriers, Operation, Syntax};
use super::{assignment, branch, has_write, method, Expr, Returns, Split, Stmt, UnaryOp};
use crate::functions::skip_docstring;
use ruff_python_ast::{
    comparable::ComparableExpr,
    helpers::{any_over_expr, is_dotted_name},
    WithItem,
};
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

fn managed(stmt: &Stmt) -> Option<(&WithItem, &Stmt)> {
    let context = stmt.as_with_stmt()?;
    let ([item], [step]) = (context.items.as_slice(), context.body.as_slice()) else {
        return None;
    };
    (!context.is_async && item.context_expr.is_call_expr() && !has_write(&item.context_expr))
        .then_some((item, step))
}

/// Only a builtin file reader supplies a value across a context exit.
/// The writer and its optional path guard can suppress errors without
/// losing any caller assignment. Keep every path lookup at its own site.
pub(in super::super) fn file_edit(
    body: &[Stmt],
    syntax: &Syntax,
    op: &Operation,
    barriers: &ScopeBarriers,
) -> Option<()> {
    let [open, edit, save] = body else {
        return None;
    };
    let (source, load) = managed(open)?;
    let file = source.context_expr.as_call_expr()?;
    let path = file.arguments.args.first()?;
    if !barriers.builtin(&file.func, "open")
        || !is_dotted_name(path)
        || !inputs(path).any(|n| op.inputs.iter().any(|arg| arg == n))
        || op.inputs.len() > 3
    {
        return None;
    }
    let path = ComparableExpr::from(path);
    let (raw, value) = assignment(load)?;
    let (reader, "read", args) = method(value)? else {
        return None;
    };
    let (result, change) = assignment(edit)?;
    let call = change.as_call_expr()?;
    let (mut destination, mut write) = managed(save)?;
    if destination.optional_vars.is_none() {
        if !any_over_expr(&destination.context_expr, |e| {
            ComparableExpr::from(e) == path
        }) {
            return None;
        }
        (destination, write) = managed(write)?;
    }
    let output = destination.context_expr.as_call_expr()?;
    let (writer, "write") = consumer(write, result)? else {
        return None;
    };
    let private = |name: &str, count| {
        op.hidden.iter().any(|n| n == name)
            && syntax
                .mentions
                .get(name)
                .is_some_and(|uses| uses.len() == count)
    };
    // Each binding is read once. The writer can reuse the reader's name.
    let uses = if reader == writer { 4 } else { 2 };
    (source.optional_vars.as_ref()?.as_name_expr()?.id == reader
        && destination.optional_vars.as_ref()?.as_name_expr()?.id == writer
        && args.is_empty()
        && is_dotted_name(&call.func)
        && !has_write(change)
        && call
            .arguments
            .iter_source_order()
            .any(|a| matches!(a.value(), Expr::Name(n) if n.id == raw))
        && ComparableExpr::from(output.arguments.args.first()?) == path
        && private(reader, uses)
        && private(writer, uses)
        && private(raw, 2)
        && private(result, 2))
    .then_some(())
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
