//! A complete search or duplicate check can own a single loop variable.
//! Require evidence from the test, the exit and the result of the scan.
use super::{assignment, inputs, siblings, Split};
use crate::dataflow::has_assignment;
use ruff_python_ast::{BoolOp, CmpOp, Expr, Stmt};

pub(super) fn lookup(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let (Some([Stmt::For(scan), finish]), [item], [out]) = (
        siblings(body, split.range),
        hidden,
        split.outputs.as_slice(),
    ) else {
        return false;
    };
    let [Stmt::If(found)] = scan.body.as_slice() else {
        return false;
    };
    !scan.is_async
        && matches!(scan.target.as_ref(), Expr::Name(n) if n.id.as_str() == item)
        && !split.inputs.is_empty()
        && split.updated.is_empty()
        && split.moved == hidden
        && matches!(scan.orelse.as_slice(), [Stmt::Raise(_)])
        && found.elif_else_clauses.is_empty()
        && matches!(found.body.as_slice(), [Stmt::Break(_)])
        && !has_assignment(&found.test)
        && inputs(&found.test).any(|name| name == item)
        && assignment(finish).is_some_and(|(name, value)| {
            name == out
                && !value.is_name_expr()
                && !has_assignment(value)
                && inputs(value).any(|n| n == item)
        })
}

/// Equalities must compare the same two records throughout. Require
/// derived collections on both sides, not just a short list of fields.
pub(super) fn duplicate_check(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let (Some([Stmt::For(scan)]), [item]) = (siblings(body, split.range), hidden) else {
        return false;
    };
    let [Stmt::If(guard)] = scan.body.as_slice() else {
        return false;
    };
    let Expr::BoolOp(test) = guard.test.as_ref() else {
        return false;
    };
    if scan.is_async
        || !scan.orelse.is_empty()
        || !matches!(scan.target.as_ref(), Expr::Name(n) if n.id.as_str() == item)
        || !guard.elif_else_clauses.is_empty()
        || !matches!(guard.body.as_slice(), [Stmt::Raise(_)])
        || test.op != BoolOp::And
        || test.values.len() < 2
        || has_assignment(&guard.test)
        || split.inputs.len() > 3
    {
        return false;
    }
    let mut compared = None;
    let mut collections = 0;
    for condition in &test.values {
        let Expr::Compare(pair) = condition else {
            return false;
        };
        let [right] = pair.comparators.as_ref() else {
            return false;
        };
        let Some(peer) = split
            .inputs
            .iter()
            .find(|n| inputs(right).any(|id| id == *n))
        else {
            return false;
        };
        if pair.ops.as_ref() != [CmpOp::Eq]
            || !inputs(&pair.left).any(|n| n == item)
            || compared.replace(peer).is_some_and(|prev| prev != peer)
        {
            return false;
        }
        if matches!(
            (pair.left.as_ref(), right),
            (Expr::SetComp(_), Expr::SetComp(_)) | (Expr::ListComp(_), Expr::ListComp(_))
        ) {
            collections += 1;
        }
    }
    collections >= 2
}
