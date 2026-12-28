//! A single local can carry several provisional values. Choosing or
//! validating the result can hide a decision even with no scratch names.
use super::{assignment, inputs, Split, Syntax};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableExpr, CmpOp, ExceptHandler, Expr, Stmt};
use ruff_text_size::Ranged;

/// The scan may decline an input, and the checked fallback may fail.
/// Limit this protocol to independent local computations with bare exits.
fn scan_exits(body: &[Stmt], selected: &str, changed: &mut bool) -> Option<usize> {
    let mut exits = 0;
    for (i, stmt) in body.iter().enumerate() {
        match stmt {
            Stmt::If(branch) => {
                exits += scan_exits(&branch.body, selected, changed)?;
                for other in &branch.elif_else_clauses {
                    exits += scan_exits(&other.body, selected, changed)?;
                }
            }
            Stmt::Return(exit) if exit.value.is_none() && i + 1 == body.len() => exits += 1,
            _ => *changed |= assignment(stmt)?.0 == selected,
        }
    }
    Some(exits)
}

/// Match a default, a search, a lookup with a checked fallback, and
/// a final projection. The caller must still need the projected value.
pub(super) fn guarded_result(body: &[Stmt]) -> Option<ruff_text_size::TextRange> {
    let body = crate::functions::skip_docstring(body);
    let [initial, Stmt::For(scan), lookup, Stmt::If(retry), result, _, _, ..] = body else {
        return None;
    };
    let (selected, default) = assignment(initial)?;
    let (name, Expr::Call(first)) = assignment(lookup)? else {
        return None;
    };
    let [fallback, Stmt::If(stop)] = retry.body.as_slice() else {
        return None;
    };
    let (alternative, Expr::Call(second)) = assignment(fallback)? else {
        return None;
    };
    let (_, Expr::Attribute(field)) = assignment(result)? else {
        return None;
    };
    let mut changed = false;
    if !scan.orelse.is_empty()
        || scan.is_async
        || !super::scope::simple_target(&scan.target)
        || scan_exits(&scan.body, selected, &mut changed)? == 0
        || !changed
        || !matches!(first.arguments.args.as_ref(), [Expr::Name(n)] if n.id == selected)
        || !first.arguments.keywords.is_empty()
        || !second.arguments.keywords.is_empty()
        || !inputs(&retry.test).any(|n| n == name)
        || !retry.elif_else_clauses.is_empty()
        || !stop.elif_else_clauses.is_empty()
        || !matches!(stop.body.as_slice(), [Stmt::Return(ret)] if ret.value.is_none())
        || alternative != name
        || ComparableExpr::from(&retry.test) != ComparableExpr::from(&stop.test)
        || ComparableExpr::from(first.func.as_ref()) != ComparableExpr::from(second.func.as_ref())
        || !matches!(second.arguments.args.as_ref(), [arg] if ComparableExpr::from(arg) == ComparableExpr::from(default))
        || field.value.as_name_expr()?.id != name
        || ruff_python_ast::helpers::any_over_body(&body[..5], |e| {
            e.is_named_expr() || super::mutation::changes_container(e)
        })
    {
        return None;
    }
    Some(initial.range().cover(result.range()))
}

fn field(value: &Expr, owner: &str) -> bool {
    matches!(value, Expr::Attribute(a) if matches!(a.value.as_ref(), Expr::Name(n) if n.id == owner))
}

/// Both alternatives must test the same attribute of the same object.
fn choice<'a>(test: &'a Expr, owner: &str) -> Option<(&'a Expr, &'a Expr)> {
    let test = test.as_compare_expr()?;
    let [value] = test.comparators.as_ref() else {
        return None;
    };
    (test.ops.as_ref() == [CmpOp::Eq]
        && field(&test.left, owner)
        && (field(value, owner) || value.is_literal_expr()))
    .then_some((&test.left, value))
}

/// A missing match or failed lookup preserves the original literal. Keep
/// the lookup and its exact exception handler under the second test.
pub(super) fn selection(body: &[Stmt], split: &Split) -> bool {
    let ([owner], [result]) = (split.inputs.as_slice(), split.outputs.as_slice()) else {
        return false;
    };
    if !split.updated.is_empty() || !split.moved.is_empty() {
        return false;
    }
    let start = body.partition_point(|s| s.end() <= split.range.start());
    let [init, Stmt::If(branch), ..] = &body[start..] else {
        return false;
    };
    if init.start() != split.range.start()
        || branch.end() != split.range.end()
        || !assignment(init).is_some_and(|(n, v)| n == result && v.is_literal_expr())
    {
        return false;
    }
    let ([direct], [other]) = (branch.body.as_slice(), branch.elif_else_clauses.as_slice()) else {
        return false;
    };
    let (Some((left, a)), Some((right, b))) = (
        choice(&branch.test, owner),
        other.test.as_ref().and_then(|test| choice(test, owner)),
    ) else {
        return false;
    };
    let [guarded @ Stmt::Try(lookup)] = other.body.as_slice() else {
        return false;
    };
    let ([step], [ExceptHandler::ExceptHandler(handler)]) =
        (lookup.body.as_slice(), lookup.handlers.as_slice())
    else {
        return false;
    };
    ComparableExpr::from(left) == ComparableExpr::from(right)
        && ComparableExpr::from(a) != ComparableExpr::from(b)
        && assignment(direct).is_some_and(|(n, v)| n == result && field(v, owner))
        && attempt(guarded, result, false)
        && matches!(handler.body.as_slice(), [Stmt::Pass(_)])
        && assignment(step).is_some_and(|(_, value)| {
            matches!(value, Expr::Subscript(_) | Expr::Call(_)) && inputs(value).any(|n| n == owner)
        })
}

/// A failed attempt can leave the old value in place, or raise within
/// a conditional fallback. Keep every attempt under its original condition.
fn attempt(stmt: &Stmt, result: &str, conditional: bool) -> bool {
    let update = match stmt {
        Stmt::Try(t) if t.orelse.is_empty() && t.finalbody.is_empty() && !t.is_star => {
            let [update] = t.body.as_slice() else {
                return false;
            };
            let mut keeps_previous = false;
            for ExceptHandler::ExceptHandler(handler) in &t.handlers {
                if handler.name.is_some() || handler.type_.as_deref().is_some_and(has_assignment) {
                    return false;
                }
                match handler.body.as_slice() {
                    [Stmt::Pass(_)] => keeps_previous = true,
                    [Stmt::Raise(_)] => {}
                    _ => return false,
                }
            }
            if !conditional && !keeps_previous {
                return false;
            }
            update
        }
        _ if conditional => stmt,
        _ => return false,
    };
    assignment(update).is_some_and(|(target, value)| target == result && !has_assignment(value))
}

/// Every replacement must be optional. An unconditional overwrite in
/// the middle would sever the connection to the original input.
fn fallback(stmt: &Stmt, seed: &str, result: &str) -> bool {
    if let Stmt::If(branch) = stmt {
        let [update] = branch.body.as_slice() else {
            return false;
        };
        return branch.elif_else_clauses.is_empty()
            && !has_assignment(&branch.test)
            && inputs(&branch.test).any(|n| n == seed || n == result)
            && attempt(update, result, true);
    }
    attempt(stmt, result, false)
}

pub(super) fn input(syntax: &Syntax, split: &Split, size: usize) -> Option<String> {
    let [result] = split.outputs.as_slice() else {
        return None;
    };
    if !split.raises || !split.updated.is_empty() || !split.moved.is_empty() {
        return None;
    }
    let body = syntax.aliases.get(&split.range.start())?.get(..size)?;
    let [initial, attempts @ .., Stmt::If(check), conversion] = body else {
        return None;
    };
    let (target, Expr::Name(seed)) = assignment(initial)? else {
        return None;
    };
    let (output, value) = assignment(conversion)?;
    let seed = seed.id.as_str();
    if conversion.end() != split.range.end()
        || target != result
        || output != result
        || !split.inputs.iter().any(|n| n == seed)
        || attempts.is_empty()
        || !attempts.iter().all(|s| fallback(s, seed, result))
        || !check.elif_else_clauses.is_empty()
        || !matches!(check.body.as_slice(), [Stmt::Raise(_)])
        || has_assignment(&check.test)
        || !inputs(&check.test).any(|n| n == result)
        || !value.is_call_expr()
        || has_assignment(value)
        || !inputs(value).any(|n| n == result)
    {
        return None;
    }
    Some(seed.to_owned())
}
