//! Updating a component also counts as changing its owner in dataflow.
//! Only allow the one call delivering the item to cross that boundary.
use super::{assignment, inputs, mutation, siblings, Dataflow, Event, Returns, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableExpr, helpers::any_over_body, Expr, ExprCall, Stmt};
use ruff_text_size::Ranged;

fn reads(value: &Expr, name: &str) -> bool {
    !has_assignment(value) && inputs(value).any(|n| n == name)
}

/// A handler binds its target just before its body and expires it on
/// exit. Only permit that single binding, its reads and automatic cleanup.
pub(super) fn private_exception(flow: &Dataflow, id: usize, hidden: &[String]) -> bool {
    let mut events = flow.steps.iter().filter_map(|step| match &step.event {
        Event::Write(n) | Event::Read(n) | Event::Delete(n) | Event::Expire(n) if *n == id => {
            Some(&step.event)
        }
        _ => None,
    });
    hidden.contains(&flow.names[id])
        && matches!(events.next(), Some(Event::Write(_)))
        && matches!(events.next(), Some(Event::Read(_)))
        && matches!(events.next_back(), Some(Event::Expire(_)))
        && events.all(|e| matches!(e, Event::Read(_)))
}

/// A key that reads one attribute of its own argument has no captures.
/// ScopeBarriers checks whether the call really resolves to the builtin.
pub(super) fn sorted_input(call: &ExprCall) -> Option<&str> {
    let ([Expr::Name(source)], [key]) = (
        call.arguments.args.as_ref(),
        call.arguments.keywords.as_ref(),
    ) else {
        return None;
    };
    let lambda = key.value.as_lambda_expr()?;
    let params = lambda.parameters.as_ref()?;
    let [param] = params.args.as_slice() else {
        return None;
    };
    let base = lambda.body.as_attribute_expr()?.value.as_name_expr()?;
    (call.func.as_name_expr()?.id == "sorted"
        && key.arg.as_ref()?.as_str() == "key"
        && params.len() == 1
        && param.default().is_none()
        && base.id == param.name().as_str())
    .then_some(source.id.as_str())
}

/// A method with four explicit arguments needs more cohesion than an
/// ordinary dispatch. Keep the selection, ordering, loop setup and both
/// deliveries together, leaving the earlier independent work in view.
pub(super) fn ordered(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    if !split.outputs.is_empty()
        || !split.updated.is_empty()
        || split.raises
        || split.returns != Returns::Never
        || hidden.len() < 5
        || split.moved != hidden
        || !split.inputs.iter().any(|n| n == "self")
        || body
            .last()
            .is_none_or(|last| last.end() != split.range.end())
    {
        return false;
    }
    let Some(run @ [Stmt::If(choice), setup @ .., Stmt::For(step)]) = siblings(body, split) else {
        return false;
    };
    let ([filtered], [other]) = (choice.body.as_slice(), choice.elif_else_clauses.as_slice())
    else {
        return false;
    };
    let [base, ordered] = other.body.as_slice() else {
        return false;
    };
    let (
        Some((items, Expr::ListComp(list))),
        Some((raw, source)),
        Some((sorted, Expr::Call(call))),
    ) = (assignment(filtered), assignment(base), assignment(ordered))
    else {
        return false;
    };
    let [clause] = list.generators.as_slice() else {
        return false;
    };
    if items != raw
        || items != sorted
        || sorted_input(call) != Some(items)
        || other.test.is_some()
        || clause.ifs.is_empty()
        || clause.is_async
        || ComparableExpr::from(source) != ComparableExpr::from(&clause.iter)
        || !reads(&step.iter, items)
        || !super::scope::simple_target(&step.target)
        || step.is_async
        || !step.orelse.is_empty()
        || !hidden.iter().any(|name| name == items)
        || setup.is_empty()
        || !setup.iter().all(|s| {
            assignment(s).is_some_and(|(n, v)| {
                hidden.iter().any(|h| h == n) && (v.is_literal_expr() || reads(v, items))
            })
        })
        || any_over_body(run, mutation::writes)
    {
        return false;
    }
    // A repeated label unrelated to the selected item is not a reason
    // to include selection or claim a five-argument operation.
    let item = match step.target.as_ref() {
        Expr::Tuple(pair) => pair.elts.last().and_then(Expr::as_name_expr),
        expr => expr.as_name_expr(),
    };
    let Some(item) = item else { return false };
    let mut deliveries = 0;
    let mut sends_item = false;
    for stmt in &step.body {
        let local = |s| assignment(s).is_some_and(|(n, _)| hidden.iter().any(|h| h == n));
        match stmt {
            Stmt::If(branch)
                if branch.elif_else_clauses.is_empty() && branch.body.iter().all(local) => {}
            Stmt::Expr(action) => {
                let Expr::Call(send) = action.value.as_ref() else {
                    return false;
                };
                if !matches!(send.func.as_ref(), Expr::Attribute(m)
                    if matches!(m.value.as_ref(), Expr::Name(n) if n.id == "self"))
                    || !send
                        .arguments
                        .args
                        .iter()
                        .any(|a| hidden.iter().any(|n| reads(a, n)))
                {
                    return false;
                }
                sends_item |= send
                    .arguments
                    .args
                    .iter()
                    .any(|a| reads(a, item.id.as_str()));
                deliveries += 1;
            }
            _ if local(stmt) => {}
            _ => return false,
        }
    }
    deliveries >= 2 && sends_item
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
