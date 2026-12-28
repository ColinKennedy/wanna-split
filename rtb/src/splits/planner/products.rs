//! When the same operation supplies multiple results, follow the actual
//! handoff between them. A common parameter alone is weak evidence.
mod partition;

use super::{
    assignment, inputs,
    mutation::{changes_container, has_write},
    related::top_level,
    scope::{simple_target, ScopeBarriers},
    sections::append_receiver,
    Operation, Returns, Split, Syntax,
};
pub(super) use partition::capture;
use ruff_python_ast::{
    comparable::ComparableExpr, helpers::any_over_body, visitor::Visitor, CmpOp, ExceptHandler,
    Expr, ExprCall, Stmt,
};
use ruff_text_size::Ranged;
use std::collections::HashSet;

/// An eager builtin consumes the generator before either product can
/// escape. No other delayed scope or assignment can hide inside it.
pub(super) fn collects(call: &ExprCall, barriers: &ScopeBarriers) -> bool {
    let [argument @ Expr::Generator(rows)] = call.arguments.args.as_ref() else {
        return false;
    };
    let [clause] = rows.generators.as_slice() else {
        return false;
    };
    let sorted = barriers.builtin(&call.func, "sorted");
    let valid_options = match call.arguments.keywords.as_ref() {
        [] => true,
        [kw] if sorted => {
            kw.arg.as_ref().is_some_and(|n| n.as_str() == "reverse")
                && matches!(kw.value, Expr::BooleanLiteral(_))
        }
        _ => false,
    };
    (sorted || barriers.builtin(&call.func, "tuple"))
        && valid_options
        && !clause.is_async
        && simple_target(&clause.target)
        && !has_write(argument)
}

fn writes(expr: &Expr) -> bool {
    expr.is_named_expr() || changes_container(expr)
}

/// A table or list can be filled explicitly. An update to an input,
/// a global, an element from the loop or a call used as a value would
/// be another effect outside the pair's interface.
pub(super) fn hidden_writes(body: &[Stmt], split: &Split, syntax: &Syntax) -> bool {
    let Some((inside, _)) = top_level(body, split) else {
        return true;
    };
    let containers: HashSet<_> = inside
        .iter()
        .filter_map(assignment)
        .filter_map(|(name, value)| {
            let built = match value {
                Expr::Dict(_) | Expr::DictComp(_) | Expr::List(_) | Expr::ListComp(_) => true,
                Expr::Call(call) => {
                    call.func.is_name_expr() && !split.inputs.iter().any(|n| reads(value, n))
                }
                _ => false,
            };
            (built && !split.inputs.iter().any(|n| n == name)).then_some(name)
        })
        .collect();
    let local = |expr: &Expr| matches!(expr, Expr::Name(n) if containers.contains(n.id.as_str()));
    any_over_body(inside, |e| match e {
        Expr::Attribute(field) if !field.ctx.is_load() => true,
        Expr::Subscript(slot) if !slot.ctx.is_load() => !local(&slot.value),
        Expr::Call(call)
            if syntax
                .discarded_calls
                .iter()
                .any(|c| c.range() == e.range()) =>
        {
            !changes_container(e)
                || call
                    .func
                    .as_attribute_expr()
                    .is_none_or(|method| match method.value.as_ref() {
                        Expr::Subscript(bucket) => !local(&bucket.value),
                        receiver => !local(receiver),
                    })
        }
        _ => writes(e),
    })
}

fn reads(expr: &Expr, name: &str) -> bool {
    inputs(expr).any(|n| n == name)
}

/// A single private series can connect a lookup table and a formatted
/// sequence. Both consumers must actually iterate it. The normal producer
/// check still verifies that the very same assignment reaches both results.
pub(super) fn series<'a>(
    body: &'a [Stmt],
    split: &Split,
    barriers: &ScopeBarriers,
    hidden: &[String],
) -> Option<(&'a str, Vec<String>)> {
    if split.outputs.len() != 2 || split.inputs.len() != 1 || !split.updated.is_empty() {
        return None;
    }
    let ([make, table, edits @ .., init, Stmt::For(step), finish], _) = top_level(body, split)?
    else {
        return None;
    };
    let (rows, value) = assignment(make)?;
    let (index, Expr::DictComp(map)) = assignment(table)? else {
        return None;
    };
    let [clause] = map.generators.as_slice() else {
        return None;
    };
    let (items, Expr::List(list)) = assignment(init)? else {
        return None;
    };
    let (result, final_value) = assignment(finish)?;
    let (push, calculations) = step.body.split_last()?;
    let append = push.as_expr_stmt()?.value.as_call_expr()?;
    if append_receiver(append)?.id != items {
        return None;
    }
    for edit in edits {
        let store = edit.as_assign_stmt()?;
        let [Expr::Subscript(slot)] = store.targets.as_slice() else {
            return None;
        };
        if slot.value.as_name_expr()?.id != index {
            return None;
        }
    }
    let bound = |target| {
        let mut syntax = Syntax::default();
        syntax.visit_expr(target);
        syntax.bound
    };
    let keys = bound(&clause.target);
    let mut needed: HashSet<_> = inputs(&append.arguments.args[0]).collect();
    for step in calculations.iter().rev() {
        let (local, value) = assignment(step)?;
        if !needed.remove(local) {
            return None;
        }
        needed.extend(inputs(value));
    }
    let collected = match value {
        Expr::Call(call) => collects(call, barriers),
        Expr::ListComp(_) => true,
        _ => false,
    };
    (collected
        && hidden.iter().any(|n| n == rows)
        && split.outputs.iter().all(|n| n == index || n == result)
        && clause.iter.as_name_expr()?.id == rows
        && inputs(map.key.as_deref()?).any(|name| keys.contains(name))
        && step.iter.as_name_expr()?.id == rows
        && list.elts.is_empty()
        && step.orelse.is_empty()
        && !step.is_async
        && simple_target(&step.target)
        && !bound(&step.target).is_disjoint(&needed)
        && reads(final_value, items))
    .then(|| (rows, vec![result.to_owned(), index.to_owned()]))
}

fn paired_call(stmt: &Stmt) -> Option<(&str, &str, &ExprCall)> {
    let assign = stmt.as_assign_stmt()?;
    let [Expr::Tuple(pair)] = assign.targets.as_slice() else {
        return None;
    };
    let [Expr::Name(a), Expr::Name(b)] = pair.elts.as_slice() else {
        return None;
    };
    (a.id != b.id).then_some((a.id.as_str(), b.id.as_str(), assign.value.as_call_expr()?))
}

/// Split once, then repeatedly split the remainder. Keep the stop test
/// before the new piece is folded into the second result.
fn walk(inside: &[Stmt], split: &Split) -> Option<[String; 2]> {
    let ([first, Stmt::While(step)], [input], [piece]) =
        (inside, split.inputs.as_slice(), split.moved.as_slice())
    else {
        return None;
    };
    let [next, Stmt::If(stop), fold] = step.body.as_slice() else {
        return None;
    };
    let (rest, result, start) = paired_call(first)?;
    let (cursor, part, advance) = paired_call(next)?;
    let (target, value) = assignment(fold)?;
    let unary = |call: &ExprCall, arg: &str| {
        call.arguments.keywords.is_empty()
            && matches!(call.arguments.args.as_ref(), [Expr::Name(n)] if n.id == arg)
    };
    (rest == cursor
        && !any_over_body(inside, writes)
        && piece == part
        && result == target
        && ComparableExpr::from(start.func.as_ref()) == ComparableExpr::from(advance.func.as_ref())
        && unary(start, input)
        && unary(advance, rest)
        && step.orelse.is_empty()
        && reads(&step.test, rest)
        && stop.elif_else_clauses.is_empty()
        && matches!(stop.body.as_slice(), [Stmt::Break(_)])
        && reads(&stop.test, part)
        && reads(value, part)
        && reads(value, result))
    .then(|| [rest.to_owned(), result.to_owned()])
}

/// One half of an acquired pair is used and released here. The other
/// escapes only on success, after the same finally clause.
pub(super) fn finalized(
    steps: &[Stmt],
    result: &str,
    checked: &str,
    split: &Split,
) -> Option<String> {
    let [setup, acquire, Stmt::Try(work)] = steps else {
        return None;
    };
    let (option, value) = assignment(setup)?;
    let (resource, output, make) = paired_call(acquire)?;
    let ([Stmt::Expr(action)], [Stmt::Expr(cleanup)]) =
        (work.body.as_slice(), work.finalbody.as_slice())
    else {
        return None;
    };
    let use_call = action.value.as_call_expr()?;
    let release = cleanup.value.as_call_expr()?;
    let direct = |arg: &Expr| matches!(arg, Expr::Name(n) if n.id==resource);
    (result == output
        && split.moved.len() == 3
        && split.inputs.len() == 2
        && split
            .moved
            .iter()
            .all(|n| [option, resource, result].contains(&n.as_str()))
        && split.inputs.iter().any(|n| n != checked && reads(value, n))
        && !any_over_body(steps, writes)
        && make
            .arguments
            .iter_source_order()
            .any(|a| reads(a.value(), option))
        && work.handlers.is_empty()
        && work.orelse.is_empty()
        && use_call.arguments.args.iter().any(direct)
        && use_call
            .arguments
            .args
            .iter()
            .any(|arg| reads(arg, checked))
        && release.arguments.keywords.is_empty()
        && matches!(release.arguments.args.as_ref(), [arg] if direct(arg)))
    .then(|| result.to_owned())
}

fn guard(stmt: &Stmt, input: &str) -> bool {
    matches!(stmt, Stmt::If(branch) if branch.elif_else_clauses.is_empty()
        && reads(&branch.test, input)
        && matches!(branch.body.as_slice(), [Stmt::Raise(_)]))
}

/// Convert peers against the same reference input and validate them as
/// a group. All writes are local rebindings. If a check fails, the
/// function exits before any caller can observe a partial replacement.
fn normalized(inside: &[Stmt], split: &Split) -> Option<Vec<String>> {
    let [Stmt::Try(checks), tail] = inside else {
        return None;
    };
    let [ExceptHandler::ExceptHandler(handler)] = checks.handlers.as_slice() else {
        return None;
    };
    let context = split
        .inputs
        .iter()
        .find(|name| !split.outputs.contains(name))?;
    if checks.is_star
        || !checks.orelse.is_empty()
        || !checks.finalbody.is_empty()
        || handler.name.is_some()
        || !matches!(handler.body.as_slice(), [Stmt::Raise(_)])
        || !guard(tail, context)
        || any_over_body(inside, writes)
    {
        return None;
    }
    let (updates, validations) = checks.body.split_at_checked(split.outputs.len())?;
    let mut fields = Vec::new();
    for update in updates {
        let (name, Expr::If(choice)) = assignment(update)? else {
            return None;
        };
        let test = choice.test.as_compare_expr()?;
        if fields.iter().any(|f| f == name)
            || !split.outputs.iter().any(|n| n == name)
            || test.left.as_name_expr()?.id != name
            || test.ops.as_ref() != [CmpOp::In]
            || !matches!(test.comparators.as_ref(), [Expr::Name(n)] if n.id.as_str()==context)
            || choice.orelse.as_name_expr()?.id != name
            || !matches!(choice.body.as_set_expr()?.elts.as_slice(), [Expr::Name(n)] if n.id == name)
        {
            return None;
        }
        fields.push(name.to_owned());
    }
    if validations.len() != split.moved.len() * 2 {
        return None;
    }
    for pair in validations.chunks_exact(2) {
        let (local, value) = assignment(&pair[0])?;
        if !split.moved.iter().any(|n| n == local)
            || !fields.iter().all(|n| reads(value, n))
            || !guard(&pair[1], local)
        {
            return None;
        }
    }
    Some(fields)
}

pub(super) fn operation(body: &[Stmt], split: &Split, hidden: &[String]) -> Option<Operation> {
    if split.returns != Returns::Never
        || hidden.is_empty()
        || hidden != split.moved
        || !(2..=3).contains(&split.outputs.len())
    {
        return None;
    }
    let (inside, after) = top_level(body, split)?;
    let mut op = Operation {
        inputs: split.inputs.clone(),
        hidden: hidden.to_vec(),
        ..Operation::default()
    };
    op.outputs = if split.updated == split.outputs
        && split.inputs.len() == split.outputs.len() + 1
        && hidden.len() >= 2
    {
        normalized(inside, split)?
    } else if split.updated.is_empty() && split.outputs.len() == 2 {
        let pair = if let Some(pair) = walk(inside, split) {
            pair
        } else {
            let (pair, source) = partition::mapping(inside, after, split)?;
            op.mutates.push(source);
            pair
        };
        if !split.outputs.iter().all(|name| pair.contains(name)) {
            return None;
        }
        pair.into()
    } else {
        return None;
    };
    Some(op)
}
