//! Updating a component also counts as changing its owner in dataflow.
//! Only allow the one call delivering the item to cross that boundary.
use super::{assignment, inputs, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{Expr, Stmt};
use ruff_text_size::Ranged;

fn reads(value: &Expr, name: &str) -> bool {
    !has_assignment(value) && inputs(value).any(|n| n == name)
}

pub(super) fn populates(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let [owner] = split.updated.as_slice() else {
        return false;
    };
    let start = body.partition_point(|s| s.end() <= split.range.start());
    let [init, Stmt::For(step), ..] = &body[start..] else {
        return false;
    };
    let (Some((source, lookup)), Expr::Name(item)) = (assignment(init), step.target.as_ref())
    else {
        return false;
    };
    let private = |name: &str| hidden.iter().any(|s| s == name);
    if init.start() != split.range.start()
        || step.end() != split.range.end()
        || !step.orelse.is_empty()
        || !split.outputs.is_empty()
        || split.inputs.len() > 3
        || !private(source)
        || !private(item.id.as_str())
        || !lookup.is_call_expr()
        || has_assignment(lookup)
        || !reads(&step.iter, source)
    {
        return false;
    }
    let [Stmt::If(skip), work @ .., Stmt::Expr(deliver)] = step.body.as_slice() else {
        return false;
    };
    if !skip.elif_else_clauses.is_empty()
        || !matches!(skip.body.as_slice(), [Stmt::Continue(_)])
        || !reads(&skip.test, item.id.as_str())
        || work.is_empty()
    {
        return false;
    }
    // Require a chain from the loop binding to a delivered argument.
    // Other statements, stores to inputs and unrelated effects stay out.
    let mut result = item.id.as_str();
    for stmt in work {
        let Some((name, value)) = assignment(stmt) else {
            return false;
        };
        if !private(name) || name == source || !reads(value, result) {
            return false;
        }
        result = name;
    }
    let Expr::Call(call) = deliver.value.as_ref() else {
        return false;
    };
    let Expr::Attribute(method) = call.func.as_ref() else {
        return false;
    };
    let Expr::Attribute(component) = method.value.as_ref() else {
        return false;
    };
    let mut base = component.value.as_ref();
    while let Expr::Attribute(attr) = base {
        base = &attr.value;
    }
    matches!(base, Expr::Name(n) if n.id.as_str() == owner)
        && !has_assignment(&deliver.value)
        && call.arguments.args.iter().any(|arg| reads(arg, result))
}
