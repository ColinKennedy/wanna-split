//! An aggregate belongs with the record that both publishes it and uses
//! it in another calculation. Encoding ends before delivery.
use super::{assignment, inputs, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{Comprehension, Expr, ExprDict, Stmt};
use ruff_text_size::Ranged;
use std::collections::HashSet;

/// Compare the iterable, not the spelling of a comprehension's bound item.
fn source<'a>(clauses: &'a [Comprehension], element: &Expr) -> Option<&'a str> {
    let [clause] = clauses else { return None };
    let item = clause.target.as_name_expr()?.id.as_str();
    if clause.is_async || element.is_name_expr() || !inputs(element).any(|n| n == item) {
        return None;
    }
    Some(clause.iter.as_name_expr()?.id.as_str())
}

/// An encoder may be followed by escaping or formatting with literal options.
fn record(value: &Expr) -> Option<&ExprDict> {
    let call = value.as_call_expr()?;
    let encoder = match call.func.as_ref() {
        Expr::Attribute(method)
            if method.value.is_call_expr()
                && call.arguments.args.iter().all(Expr::is_literal_expr)
                && call.arguments.keywords.is_empty() =>
        {
            method.value.as_call_expr()?
        }
        _ => call,
    };
    let [Expr::Dict(fields)] = encoder.arguments.args.as_ref() else {
        return None;
    };
    encoder
        .arguments
        .keywords
        .iter()
        .all(|k| k.value.is_literal_expr())
        .then_some(fields)
}

fn connected(fields: &ExprDict, rows: &str, summary: &str) -> bool {
    let mut keys = HashSet::new();
    let (mut direct, mut calculated, mut projected) = (false, false, false);
    for field in &fields.items {
        let Some(Expr::StringLiteral(key)) = &field.key else {
            return false;
        };
        if !keys.insert(key.value.to_str()) {
            return false;
        }
        match &field.value {
            Expr::Name(n) => direct |= n.id == summary,
            Expr::Call(_)
                if inputs(&field.value).any(|n| n == rows)
                    && inputs(&field.value).any(|n| n == summary) =>
            {
                calculated = true
            }
            Expr::ListComp(c) if source(&c.generators, &c.elt) == Some(rows) => projected = true,
            expr if expr.is_literal_expr() => {}
            _ => return false,
        }
    }
    direct && calculated && projected
}

pub(super) fn builds(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let ([summary], [output]) = (hidden, split.outputs.as_slice()) else {
        return false;
    };
    if !split.updated.is_empty() || split.moved != hidden {
        return false;
    }
    let start = body.partition_point(|s| s.end() <= split.range.start());
    let [derive, encode, ..] = &body[start..] else {
        return false;
    };
    if derive.start() != split.range.start() || encode.end() != split.range.end() {
        return false;
    }
    let (Some((local, Expr::Call(call))), Some((result, value))) =
        (assignment(derive), assignment(encode))
    else {
        return false;
    };
    let [Expr::Generator(g)] = call.arguments.args.as_ref() else {
        return false;
    };
    let Some(rows) = source(&g.generators, &g.elt) else {
        return false;
    };
    local == summary
        && result == output
        && call.arguments.keywords.is_empty()
        && split.inputs.iter().any(|n| n == rows)
        && !has_assignment(value)
        && record(value).is_some_and(|fields| connected(fields, rows, summary))
}
