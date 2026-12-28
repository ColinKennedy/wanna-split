//! A repeated write protocol can end several different guarded operations.
//! Keep its bookkeeping, optional preparation and final write together.
use super::{assignment, inputs, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{comparable::ComparableStmt, Expr, Stmt};
use ruff_text_size::{Ranged, TextSize};
use std::collections::HashMap;

#[derive(Default)]
pub(super) struct Branches<'a> {
    bodies: HashMap<TextSize, &'a [Stmt]>,
}

fn reads(value: &Expr, name: &str) -> bool {
    !has_assignment(value) && inputs(value).any(|n| n == name)
}

fn on_receiver(mut expr: &Expr, name: &str) -> bool {
    while let Expr::Attribute(attr) = expr {
        expr = &attr.value;
    }
    matches!(expr, Expr::Name(base) if base.id.as_str() == name)
}

fn adjusts(stmt: &Stmt, owner: &str) -> bool {
    match stmt {
        Stmt::Assign(a) => matches!(a.targets.as_slice(), [Expr::Attribute(target)]
            if on_receiver(&target.value, owner) && a.value.is_literal_expr()),
        Stmt::Expr(s) => matches!(s.value.as_ref(), Expr::Call(c)
            if c.arguments.is_empty() && c.func.is_attribute_expr() && on_receiver(&c.func, owner)),
        _ => false,
    }
}

/// All three steps must operate on the same receiver and temporary value.
fn writes(stmts: &[Stmt], owner: &str, value: &str) -> bool {
    let [Stmt::AugAssign(count), Stmt::If(prepare), Stmt::Expr(action)] = stmts else {
        return false;
    };
    let [transform] = prepare.body.as_slice() else {
        return false;
    };
    let Some((local, rhs)) = assignment(transform) else {
        return false;
    };
    let Some(call) = action.value.as_call_expr() else {
        return false;
    };
    count.target.is_attribute_expr()
        && on_receiver(&count.target, owner)
        && reads(&count.value, value)
        && prepare.elif_else_clauses.is_empty()
        && reads(&prepare.test, owner)
        && local == value
        && reads(rhs, value)
        && call.func.is_attribute_expr()
        && on_receiver(&call.func, owner)
        && call.arguments.keywords.is_empty()
        && matches!(call.arguments.args.as_ref(), [Expr::Name(n)] if n.id.as_str()==value)
}

fn same_steps(a: &[Stmt], b: &[Stmt]) -> bool {
    a.iter()
        .map(ComparableStmt::from)
        .eq(b.iter().map(ComparableStmt::from))
}

fn selects(first: &Stmt, value: &str, input: &str) -> bool {
    let Stmt::If(choice) = first else {
        return false;
    };
    let producer = |body: &[Stmt]| {
        matches!(body, [only] if
        matches!(assignment(only),Some((target,rhs)) if target==value && reads(rhs,input)))
    };
    choice.elif_else_clauses.len() >= 2
        && reads(&choice.test, input)
        && producer(&choice.body)
        && choice
            .elif_else_clauses
            .last()
            .is_some_and(|arm| arm.test.is_none())
        && choice.elif_else_clauses.iter().all(|arm| {
            arm.test.as_ref().is_none_or(|test| reads(test, input)) && producer(&arm.body)
        })
}

/// A second, conditional write of a literal may depend on the new cursor.
/// The updated cursor is the only result the caller needs back.
fn continuation(body: &[Stmt], value: &str, owner: &str, cursor: &str) -> bool {
    let [init, Stmt::If(change), steps @ .., Stmt::If(extra)] = body else {
        return false;
    };
    let [advance] = change.body.as_slice() else {
        return false;
    };
    let [literal, tail @ ..] = extra.body.as_slice() else {
        return false;
    };
    let Some((first, source)) = assignment(init) else {
        return false;
    };
    let Some((updated, next)) = assignment(advance) else {
        return false;
    };
    let Some((second, data)) = assignment(literal) else {
        return false;
    };
    first == value
        && reads(source, cursor)
        && updated == cursor
        && next.is_name_expr()
        && reads(&change.test, cursor)
        && change.elif_else_clauses.is_empty()
        && extra.elif_else_clauses.is_empty()
        && reads(&extra.test, cursor)
        && second == value
        && data.is_literal_expr()
        && writes(tail, owner, value)
        && steps.len() > tail.len()
        && same_steps(&steps[..tail.len()], tail)
        && steps[tail.len()..].iter().all(|s| adjusts(s, owner))
}

impl<'a> Branches<'a> {
    pub(super) fn record(&mut self, body: &'a [Stmt]) {
        if body.len() >= 4 {
            self.bodies.insert(body[0].start(), body);
        }
    }

    pub(super) fn writer(&self, split: &Split) -> Option<String> {
        let [temp] = split.moved.as_slice() else {
            return None;
        };
        let mut updated = split.updated.iter().filter(|n| !split.outputs.contains(n));
        let owner = updated.next()?;
        if updated.next().is_some() || !split.inputs.contains(owner) {
            return None;
        }
        let suite = self.bodies.get(&split.range.start())?;
        let body = &suite[..suite.partition_point(|s| s.end() <= split.range.end())];
        let valid = match split.outputs.as_slice() {
            [] if split.inputs.len() == 2 && body.len() == 4 => {
                let input = split.inputs.iter().find(|n| *n != owner)?;
                let steps = &body[1..];
                selects(&body[0], temp, input)
                    && writes(steps, owner, temp)
                    && self.bodies.values().any(|other| {
                        other[0].start() != body[0].start()
                            && other.windows(steps.len()).any(|w| same_steps(w, steps))
                    })
            }
            [cursor] if split.inputs.contains(cursor) && body.len() == suite.len() => {
                continuation(body, temp, owner, cursor)
            }
            _ => false,
        };
        valid.then(|| owner.clone())
    }
}
