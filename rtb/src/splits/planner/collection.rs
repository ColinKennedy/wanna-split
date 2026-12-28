//! A collection can own a complete traversal or a dispatch branch.
use super::{assignment, inputs, scope::ScopeBarriers, Split, Syntax};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableExpr, ExceptHandler, Expr, Stmt};
use ruff_text_size::Ranged;

fn reads(value: &Expr, name: &str) -> bool {
    !has_assignment(value) && inputs(value).any(|n| n == name)
}

/// Keep the input decision and a separate use on another path in the
/// caller. A single guard with an empty default leaves only a wrapper.
fn branch<'a>(
    body: &'a [Stmt],
    syntax: &Syntax,
    split: &Split,
    source: &str,
) -> Option<&'a [Stmt]> {
    let Stmt::If(choice) = body
        .iter()
        .find(|s| s.range().contains_range(split.range))?
    else {
        return None;
    };
    let first = (choice.test.as_ref(), choice.body.as_slice());
    let others = choice.elif_else_clauses.iter().map(|clause| {
        (
            clause.test.as_ref().unwrap_or(&choice.test),
            clause.body.as_slice(),
        )
    });
    let (test, suite) = std::iter::once(first).chain(others).find(|(_, suite)| {
        suite
            .first()
            .is_some_and(|s| s.start() == split.range.start())
    })?;
    let start = choice.body.first()?.start();
    let other_path = syntax.mentions.get(source)?.iter().any(|at| {
        at.start() >= start
            && !test.range().contains_range(*at)
            && !split.range.contains_range(*at)
            && !syntax.forwarding.iter().any(|s| s.contains_range(*at))
    });
    (other_path && reads(test, source) && suite.last()?.end() == split.range.end()).then_some(suite)
}

fn alternatives<'a>(stmt: &'a Stmt, item: &str) -> Option<(&'a [Stmt], &'a [Stmt])> {
    match stmt {
        Stmt::Try(t) if !t.is_star && t.orelse.is_empty() && t.finalbody.is_empty() => {
            let [ExceptHandler::ExceptHandler(handler)] = t.handlers.as_slice() else {
                return None;
            };
            (handler.name.is_none() && !has_assignment(handler.type_.as_deref()?))
                .then_some((&t.body, &handler.body))
        }
        Stmt::If(choice) if reads(&choice.test, item) => {
            let [fallback] = choice.elif_else_clauses.as_slice() else {
                return None;
            };
            fallback
                .test
                .is_none()
                .then_some((&choice.body, &fallback.body))
        }
        _ => None,
    }
}

fn methods(value: &Expr, barriers: &ScopeBarriers) -> Option<[&'static str; 2]> {
    match value {
        Expr::List(list) if list.elts.is_empty() => Some(["append", "extend"]),
        Expr::Call(call) if call.arguments.is_empty() => {
            if barriers.builtin(&call.func, "set") {
                Some(["add", "update"])
            } else {
                barriers
                    .builtin(&call.func, "list")
                    .then_some(["append", "extend"])
            }
        }
        _ => None,
    }
}

/// Neighboring traversals often reuse loop variables. Those names do
/// not disappear from the caller. Look for nested iteration feeding a
/// single fresh collection instead of counting them as hidden locals.
pub(super) fn nested_selection(
    body: &[Stmt],
    syntax: &Syntax,
    split: &Split,
    barriers: &ScopeBarriers,
) -> bool {
    let [output] = split.outputs.as_slice() else {
        return false;
    };
    let Some(([initial, step], _)) = super::related::top_level(body, split) else {
        return false;
    };
    let Some((name, value)) = assignment(initial) else {
        return false;
    };
    let Some(methods) = methods(value, barriers) else {
        return false;
    };
    if name != output
        || !split.updated.is_empty()
        || split.moved.len() < 3
        || ruff_python_ast::helpers::any_over_body(std::slice::from_ref(step), |e| match e {
            Expr::Subscript(slot) => !slot.ctx.is_load(),
            Expr::Attribute(attr) => !attr.ctx.is_load(),
            Expr::Call(call)
                if syntax
                    .discarded_calls
                    .iter()
                    .any(|c| c.range() == call.range()) =>
            {
                false
            }
            _ => super::mutation::writes(e),
        })
        || !syntax.loop_bodies.values().any(|suite| {
            step.range().contains_range(*suite)
                && syntax
                    .loop_bodies
                    .keys()
                    .any(|inner| suite.contains_range(*inner))
        })
    {
        return false;
    }
    let mut adds = false;
    for call in syntax
        .discarded_calls
        .iter()
        .filter(|c| step.range().contains_range(c.range()))
    {
        let Some(method) = call.func.as_attribute_expr() else {
            return false;
        };
        let [arg] = call.arguments.args.as_ref() else {
            return false;
        };
        if !matches!(method.value.as_ref(), Expr::Name(n) if n.id == name)
            || !methods.contains(&method.attr.as_str())
            || !call.arguments.keywords.is_empty()
            || super::mutation::has_write(arg)
            || !inputs(arg).any(|n| split.moved.iter().any(|local| local == n))
        {
            return false;
        }
        adds = true;
    }
    adds
}

fn contribution<'a>(
    suite: &'a [Stmt],
    result: &str,
    item: &str,
    methods: &[&str],
) -> Option<&'a Expr> {
    let [Stmt::Expr(s)] = suite else { return None };
    let call = s.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let [value] = call.arguments.args.as_ref() else {
        return None;
    };
    (method.value.as_name_expr()?.id == result
        && methods.contains(&method.attr.as_str())
        && call.arguments.keywords.is_empty()
        && !value.is_starred_expr()
        && reads(value, item))
    .then_some(value)
}

pub(super) fn builder(
    body: &[Stmt],
    syntax: &Syntax,
    split: &Split,
    barriers: &ScopeBarriers,
) -> Option<String> {
    let [source] = split.inputs.as_slice() else {
        return None;
    };
    let [initial, Stmt::For(step), Stmt::Return(ret)] = branch(body, syntax, split, source)? else {
        return None;
    };
    let (result, value) = assignment(initial)?;
    let item = step.target.as_name_expr()?.id.as_str();
    let [choice] = step.body.as_slice() else {
        return None;
    };
    if !split.outputs.is_empty()
        || !split.updated.is_empty()
        || split.moved.len() != 2
        || !syntax.confined(item, split.range)
        || step.is_async
        || !step.orelse.is_empty()
        || !reads(&step.iter, source)
        || ret.value.as_deref()?.as_name_expr()?.id != result
    {
        return None;
    }
    // Another branch can reuse the spelling. Here it can occur only at
    // initialization, the two writes and the return.
    let mentions = syntax
        .mentions
        .get(result)?
        .iter()
        .filter(|at| split.range.contains_range(**at));
    if mentions.count() != 4 {
        return None;
    }
    let methods = methods(value, barriers)?;
    let (direct, fallback) = alternatives(choice, item)?;
    let a = contribution(direct, result, item, &methods)?;
    let b = contribution(fallback, result, item, &methods)?;
    // Two field reads alone rarely justify introducing another name.
    ((a.is_call_expr() || b.is_call_expr()) && ComparableExpr::from(a) != ComparableExpr::from(b))
        .then(|| result.to_owned())
}
