//! Check what the caller still does after moving a top-level producer.
use super::{
    assignment, mutation::changes_container, prepares_argument, related::top_level,
    scope::ScopeBarriers, Operation, Split,
};
use crate::functions::skip_docstring;
use ruff_python_ast::{
    comparable::ComparableExpr, helpers::is_dotted_name, Expr, Stmt, StmtFunctionDef,
};
use ruff_text_size::{Ranged, TextRange};

/// Converting one item to an iterable of one still only prepares input.
fn wraps_singleton(value: &Expr) -> bool {
    let Expr::If(choice) = value else {
        return false;
    };
    let (Expr::Call(test), Expr::Name(other)) = (choice.test.as_ref(), choice.orelse.as_ref())
    else {
        return false;
    };
    if !matches!(test.func.as_ref(), Expr::Name(n) if n.id == "isinstance")
        || !matches!(test.arguments.args.as_ref(), [Expr::Name(n), _] if n.id == other.id)
    {
        return false;
    }
    let elements = match choice.body.as_ref() {
        Expr::Tuple(t) => &t.elts,
        Expr::List(l) => &l.elts,
        _ => return false,
    };
    matches!(elements.as_slice(), [Expr::Name(n)] if n.id == other.id)
}

fn argument_setup(statement: &Stmt) -> bool {
    let Stmt::Assign(a) = statement else {
        return false;
    };
    matches!(a.targets.as_slice(), [Expr::Name(_)])
        && (prepares_argument(&a.value) || wraps_singleton(&a.value))
}

/// Peeling off one or more simple copies before a final dispatch still
/// delegates the entire job. Check the caller, not an inner loop's suite.
pub(super) fn only_snapshots(body: &[Stmt], split: &Split, barriers: &ScopeBarriers) -> bool {
    let body = skip_docstring(body);
    let Some((run, [])) = top_level(body, split) else {
        return false;
    };
    body[..body.len() - run.len()].iter().all(|stmt| {
        if argument_setup(stmt) {
            return true;
        }
        let Some((_, Expr::Call(call))) = assignment(stmt) else {
            return false;
        };
        matches!(call.arguments.args.as_ref(), [Expr::Name(_)])
            && call.arguments.keywords.is_empty()
            && ["list", "tuple", "set"]
                .iter()
                .any(|name| barriers.builtin(&call.func, name))
    })
}

fn only_setup(before: &[Stmt], pair: bool) -> bool {
    if before.iter().all(|s| {
        argument_setup(s)
            || matches!(s, Stmt::If(branch) if branch.elif_else_clauses.is_empty()
            && matches!(branch.body.as_slice(), [Stmt::Raise(_)]))
    }) {
        return true;
    }
    // Unpacking and repacking two outputs costs more than it saves when
    // the caller just gets a receiver and passes it to the helper.
    let [Stmt::Assign(a), rest @ ..] = before else {
        return false;
    };
    pair && matches!(a.targets.as_slice(), [Expr::Name(_)])
        && a.value.as_call_expr().is_some_and(|call| {
            call.arguments.is_empty()
                && matches!(call.func.as_ref(), Expr::Attribute(attr) if attr.value.is_name_expr())
        })
        && rest.iter().all(argument_setup)
}

fn packs_fields(value: &Expr, fields: [&str; 2]) -> bool {
    let Expr::Call(call) = value else {
        return false;
    };
    call.arguments.args.is_empty()
        && call.arguments.keywords.len() == 2
        && fields.iter().all(|field| {
            call.arguments.keywords.iter().any(|kw| {
                kw.arg.as_ref().is_some_and(|key| key.as_str() == *field)
                    && matches!(&kw.value, Expr::Name(n) if n.id == *field)
            })
        })
}

fn unary_input<'a>(value: &'a Expr, outputs: &[String]) -> Option<&'a str> {
    let call = value.as_call_expr()?;
    let function = call.func.as_name_expr()?.id.as_str();
    let [Expr::Name(input)] = call.arguments.args.as_ref() else {
        return None;
    };
    (call.arguments.keywords.is_empty() && !outputs.iter().any(|name| name == function))
        .then_some(input.id.as_str())
}

/// Converting each component separately still leaves the caller
/// unpacking the helper's result just to return another pair.
fn converts_pair(value: &Expr, outputs: &[String]) -> bool {
    let (Expr::Tuple(pair), [a, b]) = (value, outputs) else {
        return false;
    };
    let [left, right] = pair.elts.as_slice() else {
        return false;
    };
    matches!((unary_input(left, outputs), unary_input(right, outputs)), (Some(x), Some(y))
        if (x == a && y == b) || (x == b && y == a))
}

/// A pair should earn its unpacking cost. If one value goes straight
/// into a field and the other through a single unary call, shortening
/// the range by that call leaves the same unpack-and-repack handoff.
fn repacks_pair(value: &Expr, outputs: &[String], after: &[Stmt]) -> bool {
    let [a, b] = outputs else { return false };
    if after.is_empty() {
        return packs_fields(value, [a, b]);
    }
    let [Stmt::Assign(assign)] = after else {
        return false;
    };
    let ([Expr::Name(target)], Some(input)) = (
        assign.targets.as_slice(),
        unary_input(&assign.value, outputs),
    ) else {
        return false;
    };
    let other = if input == a {
        b
    } else if input == b {
        a
    } else {
        return false;
    };
    packs_fields(value, [other, target.id.as_str()])
}

/// Pulling two values from the same stack is one ordered operation.
/// Leaving just the first pop outside would hide the second one.
fn separates_reads(before: &[Stmt], inside: &[Stmt]) -> bool {
    let ([setup @ .., previous], [first, ..]) = (before, inside) else {
        return false;
    };
    let (Some((_, left)), Some((_, right))) = (assignment(previous), assignment(first)) else {
        return false;
    };
    only_setup(setup, false)
        && changes_container(left)
        && ComparableExpr::from(left) == ComparableExpr::from(right)
}

/// Only count packaging of the helper's own outputs. A dynamic separator,
/// another field, or a calculation gives the caller a separate decision.
fn packages_outputs(value: &Expr, outputs: &[String]) -> bool {
    let is_output =
        |expr: &Expr| matches!(expr, Expr::Name(n) if outputs.iter().any(|s| s == n.id.as_str()));
    match value {
        Expr::Name(_) => is_output(value),
        Expr::Tuple(t) => t.elts.len() == outputs.len() && t.elts.iter().all(is_output),
        Expr::Call(call) if call.arguments.keywords.is_empty() => {
            let [arg] = call.arguments.args.as_ref() else {
                return false;
            };
            is_output(arg)
                && match call.func.as_ref() {
                    Expr::Name(n) => matches!(
                        n.id.as_str(),
                        "list" | "tuple" | "dict" | "set" | "frozenset"
                    ),
                    Expr::Attribute(a) => {
                        a.attr.as_str() == "join"
                            && matches!(a.value.as_ref(), Expr::StringLiteral(_))
                    }
                    _ => false,
                }
        }
        _ => false,
    }
}

/// Sending a finished value to a single destination can be as thin as
/// returning it. Choosing a destination or passing more data adds work.
fn forwarded_value(statement: &Stmt) -> Option<&Expr> {
    match statement {
        Stmt::Return(ret) => ret.value.as_deref(),
        Stmt::Expr(stmt) => {
            let call = stmt.value.as_call_expr()?;
            let [value] = call.arguments.args.as_ref() else {
                return None;
            };
            (call.arguments.keywords.is_empty() && is_dotted_name(&call.func)).then_some(value)
        }
        _ => None,
    }
}

/// Match the final update even when a conditional or loop controls it.
fn last_update(statement: &Stmt) -> Option<(&str, &str)> {
    match statement {
        Stmt::For(f) if f.orelse.is_empty() => last_update(f.body.last()?),
        Stmt::If(branch) if branch.elif_else_clauses.is_empty() => last_update(branch.body.last()?),
        Stmt::Expr(s) => {
            let call = s.value.as_call_expr()?;
            let method = call.func.as_attribute_expr()?;
            let receiver = method.value.as_name_expr()?;
            Some((receiver.id.as_str(), method.attr.as_str()))
        }
        _ => None,
    }
}

pub(super) fn would_empty_or_fragment_caller(
    function: &StmtFunctionDef,
    op: &Operation,
    range: TextRange,
) -> bool {
    let statements = skip_docstring(&function.body);
    // Splitting independent checks away from a row of plain field copies
    // conceals the argument rules and leaves no higher-level operation.
    if op.checks
        && op.inputs.len() > 1
        && statements
            .first()
            .is_some_and(|s| s.start() == range.start())
    {
        let after = &statements[statements.partition_point(|s| s.end() <= range.end())..];
        if !after.is_empty() && after.iter().all(|s| matches!(s, Stmt::Assign(a)
            if matches!(a.targets.as_slice(), [Expr::Attribute(field)] if field.value.is_name_expr())
                && a.value.is_name_expr())) {
            return true;
        }
    }
    let [body @ .., last] = statements else {
        return false;
    };
    let Some(value) = forwarded_value(last) else {
        return false;
    };
    if op.outputs.is_empty() {
        return false;
    }
    let (before, rest) = body.split_at(body.partition_point(|s| s.end() <= range.start()));
    if rest.first().is_none_or(|s| s.start() != range.start()) {
        return false;
    }
    let (inside, after) = rest.split_at(rest.partition_point(|s| s.end() <= range.end()));
    if !only_setup(before, op.outputs.len() == 2) {
        return after.is_empty()
            && op.outputs.len() == 1
            && separates_reads(before, inside)
            && packages_outputs(value, &op.outputs);
    }
    if repacks_pair(value, &op.outputs, after)
        || (after.is_empty() && last.is_return_stmt() && converts_pair(value, &op.outputs))
    {
        return true;
    }
    if !packages_outputs(value, &op.outputs) {
        return false;
    }
    if after.is_empty() {
        return true;
    }
    // Cutting an accumulator earlier is no improvement if the caller must
    // continue the same updates, possibly with a second output as input.
    let Some((object, method)) = inside.last().and_then(last_update) else {
        return false;
    };
    op.outputs.iter().any(|s| s == object)
        && after
            .iter()
            .all(|s| last_update(s) == Some((object, method)))
}
