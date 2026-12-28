//! Whole collection policies and loops that own one resource per item.
use super::{
    assignment, inputs, mutation::has_write, scope::ScopeBarriers, Operation, Split, Syntax,
};
use crate::dataflow::has_assignment;
use ruff_python_ast::{
    comparable::ComparableExpr, helpers::is_dotted_name, ExceptHandler, Expr, Number, Stmt, StmtIf,
    UnaryOp,
};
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
            (handler.name.is_none() && !has_write(handler.type_.as_deref()?))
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
            || has_write(arg)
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

/// The handle is acquired from the current item and used only inside
/// this suite. A typed handler may ignore failure of this one item.
fn resource<'a>(suite: &'a [Stmt], item: &str, syntax: &Syntax) -> Option<(&'a str, &'a [Stmt])> {
    let suite = if let [attempt @ Stmt::Try(_)] = suite {
        let (body, [Stmt::Pass(_)]) = alternatives(attempt, item)? else {
            return None;
        };
        body
    } else {
        suite
    };
    let [Stmt::With(context)] = suite else {
        return None;
    };
    let [manager] = context.items.as_slice() else {
        return None;
    };
    let handle = manager.optional_vars.as_ref()?.as_name_expr()?.id.as_str();
    (!context.is_async
        && manager.context_expr.is_call_expr()
        && reads(&manager.context_expr, item)
        && !has_write(&manager.context_expr)
        && syntax.confined(handle, context.range())
        && syntax.mentions.get(handle)?.len() == 2)
        .then_some((handle, &context.body))
}

/// The same list element is checked, prepared if necessary and selected
/// after all the writes. Leave each lookup at its original position.
fn selected_item(
    build: &Stmt,
    check: &StmtIf,
    iter: &Expr,
    finish: &Stmt,
    op: &Operation,
) -> Option<()> {
    let (items, source @ Expr::ListComp(_)) = assignment(build)? else {
        return None;
    };
    let (result, selected @ Expr::Subscript(slot)) = assignment(finish)? else {
        return None;
    };
    let [Stmt::Expr(action)] = check.body.as_slice() else {
        return None;
    };
    let test = match check.test.as_ref() {
        Expr::UnaryOp(neg) if neg.op == UnaryOp::Not => &neg.operand,
        other => other,
    };
    let index = match slot.slice.as_ref() {
        Expr::UnaryOp(neg) if neg.op == UnaryOp::USub => &neg.operand,
        other => other,
    };
    let uses_item = |expr: &Expr| {
        expr.as_call_expr().is_some_and(|call| {
            is_dotted_name(&call.func)
                && !has_write(expr)
                && call.arguments.keywords.is_empty()
                && matches!(call.arguments.args.as_ref(), [arg]
                    if ComparableExpr::from(arg) == ComparableExpr::from(selected))
        })
    };
    (op.outputs == [result]
        && op.inputs.iter().any(|n| n == result)
        && op.inputs.iter().all(|n| reads(source, n))
        && op.hidden.iter().any(|n| n == items)
        && !has_write(source)
        && iter.as_name_expr()?.id == items
        && slot.value.as_name_expr()?.id == items
        && matches!(index.as_number_literal_expr()?.value, Number::Int(_))
        && check.elif_else_clauses.is_empty()
        && uses_item(test)
        && uses_item(&action.value))
    .then_some(())
}

/// A loop can either send one prepared value to each handle or collect
/// values from the handle into a fresh container. No assignment in a
/// context needs to survive a suppressed error.
pub(super) fn resource_loop(
    body: &[Stmt],
    syntax: &Syntax,
    op: &Operation,
    updated: &[String],
    barriers: &ScopeBarriers,
) -> Option<()> {
    let (initial, step, selected) = match body {
        [initial, Stmt::For(step)] if updated.is_empty() => (initial, step, false),
        [build, Stmt::If(check), initial, Stmt::For(step), finish] if updated == op.outputs => {
            selected_item(build, check, &step.iter, finish, op)?;
            (initial, step, true)
        }
        _ => return None,
    };
    let (name, value) = assignment(initial)?;
    let item = step.target.as_name_expr()?.id.as_str();
    if step.is_async
        || !step.orelse.is_empty()
        || op.inputs.len() > 3
        || has_write(&step.iter)
        || has_write(value)
        || !op.hidden.iter().any(|n| n == item)
    {
        return None;
    }
    match op.outputs.as_slice() {
        outputs if outputs.is_empty() || selected => {
            let (handle, [Stmt::Expr(action)]) = resource(&step.body, item, syntax)? else {
                return None;
            };
            let call = action.value.as_call_expr()?;
            (op.hidden.len() == 3 + usize::from(selected)
                && op.hidden.iter().any(|n| n == name)
                && call.func.as_attribute_expr()?.value.as_name_expr()?.id == handle
                && call.arguments.keywords.is_empty()
                && matches!(call.arguments.args.as_ref(), [Expr::Name(n)] if n.id == name))
            .then_some(())
        }
        [result] if result == name && op.hidden.len() == 2 => {
            let methods = methods(value, barriers)?;
            let suite = if let [choice @ Stmt::If(branch)] = step.body.as_slice() {
                let (load, direct) = alternatives(choice, item)?;
                if has_write(&branch.test)
                    || has_write(contribution(direct, result, item, &methods)?)
                {
                    return None;
                }
                load
            } else {
                &step.body
            };
            let (handle, read) = resource(suite, item, syntax)?;
            let value = contribution(read, result, handle, &methods)?;
            if has_write(value) {
                return None;
            }
            // The collection receives a read result, never the handle.
            let mut source = value;
            while let Expr::Call(call) = source {
                source = &call.func.as_attribute_expr()?.value;
            }
            (value.is_call_expr() && source.as_name_expr()?.id == handle).then_some(())
        }
        _ => None,
    }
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
