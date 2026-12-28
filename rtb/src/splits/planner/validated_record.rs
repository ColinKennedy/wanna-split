//! A failed lookup raises. On success, build one record before evaluating
//! the destination of the final append, which still belongs to the caller.
use super::{
    assignment,
    mutation::{changes_container, has_write},
    Operation, Split, Syntax,
};
use ruff_python_ast::{CmpOp, Expr, Stmt, StmtIf};
use ruff_text_size::Ranged;

/// Both fields come from the same lookup result, via distinct selectors.
fn field<'a>(value: &'a Expr, parsed: &str) -> Option<(&'a str, &'a str)> {
    let call = value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let [Expr::StringLiteral(key)] = call.arguments.args.as_ref() else {
        return None;
    };
    (method.value.as_name_expr()?.id == parsed
        && call.arguments.keywords.is_empty()
        && !changes_container(value))
    .then_some((method.attr.as_str(), key.value.to_str()))
}

/// The optional field must extend the fresh dictionary with the tested value.
fn record<'a>(initial: &'a Stmt, optional: &'a StmtIf, parsed: &str) -> Option<(&'a str, &'a str)> {
    let (name, Expr::Dict(fields)) = assignment(initial)? else {
        return None;
    };
    let [required] = fields.items.as_slice() else {
        return None;
    };
    let first_key = required.key.as_ref()?.as_string_literal_expr()?;
    let (reader, first) = field(&required.value, parsed)?;
    let binding = optional.test.as_named_expr()?;
    let local = binding.target.as_name_expr()?.id.as_str();
    let (other_reader, second) = field(&binding.value, parsed)?;
    let [Stmt::Assign(store)] = optional.body.as_slice() else {
        return None;
    };
    let [Expr::Subscript(slot)] = store.targets.as_slice() else {
        return None;
    };
    (optional.elif_else_clauses.is_empty()
        && reader == other_reader
        && first != second
        && slot.value.as_name_expr()?.id == name
        && slot.slice.as_string_literal_expr()?.value.to_str() != first_key.value.to_str()
        && store.value.as_name_expr()?.id == local)
        .then_some((name, local))
}

/// Only a plain list or a literal-key lookup may receive the completed record.
fn destination<'a>(expr: &'a Expr, output: &str) -> Option<(&'a str, &'a Expr)> {
    let append = expr.as_call_expr()?;
    let method = append.func.as_attribute_expr()?;
    if method.attr.as_str() != "append"
        || !matches!(append.arguments.args.as_ref(), [Expr::Name(n)] if n.id == output)
        || !append.arguments.keywords.is_empty()
    {
        return None;
    }
    let base = match method.value.as_ref() {
        Expr::Subscript(slot) if slot.slice.is_string_literal_expr() => slot.value.as_ref(),
        other => other,
    };
    Some((base.as_name_expr()?.id.as_str(), &method.value))
}

/// Keep the complete if/else as the reported range. Only the raise exits
/// before the append, so an ordinary returned value needs no status flag.
pub(super) fn operation(
    body: &[Stmt],
    split: &Split,
    hidden: &[String],
    syntax: &Syntax,
    source: &str,
) -> Option<Operation> {
    if split.inputs.len() != 2 || hidden.len() != 3 || split.moved != hidden {
        return None;
    }
    let start = body.partition_point(|s| s.end() <= split.range.start());
    let [lookup, Stmt::If(branch), ..] = &body[start..] else {
        return None;
    };
    let (parsed, value @ Expr::Call(call)) = assignment(lookup)? else {
        return None;
    };
    let [argument] = call.arguments.args.as_ref() else {
        return None;
    };
    let base = match argument {
        Expr::Attribute(attr) => attr.value.as_ref(),
        other => other,
    };
    let input = base.as_name_expr()?.id.as_str();
    let test = branch.test.as_compare_expr()?;
    let ([Stmt::Raise(failure)], [success]) =
        (branch.body.as_slice(), branch.elif_else_clauses.as_slice())
    else {
        return None;
    };
    if lookup.start() != split.range.start()
        || branch.end() != split.range.end()
        || !call.arguments.keywords.is_empty()
        || test.left.as_name_expr()?.id != parsed
        || test.ops.as_ref() != [CmpOp::Is]
        || !matches!(test.comparators.as_ref(), [Expr::NoneLiteral(_)])
        || failure.cause.is_some()
        || success.test.is_some()
    {
        return None;
    }
    let [initial, Stmt::If(optional), Stmt::Expr(last)] = success.body.as_slice() else {
        return None;
    };
    let (output, local) = record(initial, optional, parsed)?;
    let (receiver, target) = destination(&last.value, output)?;
    // Count even shadowed references. A comprehension can read the outer
    // destination in its iterable before binding the same name locally.
    let early_read = |name: &str| {
        syntax.mentions.get(name).is_some_and(|mentions| {
            mentions
                .iter()
                .any(|at| value.range().contains_range(*at) || failure.range().contains_range(*at))
        })
    };
    if receiver == input
        || early_read(receiver)
        || hidden.iter().any(|name| early_read(name))
        || has_write(value)
        || has_write(failure.exc.as_deref()?)
        || ![input, receiver]
            .iter()
            .all(|&n| split.inputs.iter().any(|s| s == n))
        || !hidden
            .iter()
            .all(|s| [parsed, output, local].contains(&s.as_str()))
    {
        return None;
    }
    Some(Operation {
        inputs: vec![input.to_owned()],
        outputs: vec![output.to_owned()],
        hidden: hidden.iter().filter(|s| *s != output).cloned().collect(),
        caller_append: Some(source[target.range()].to_owned()),
        ..Operation::default()
    })
}
