//! A complete search or duplicate check can own a single loop variable.
//! Require evidence from the test, the exit and the result of the scan.
use super::{assignment, inputs, mutation::writes, siblings, Operation, Split};
use ruff_python_ast::{
    comparable::ComparableExpr, helpers::any_over_body, BoolOp, CmpOp, Expr, Stmt, StmtFor, StmtIf,
    UnaryOp,
};

/// A scan tests each literal against the same input and can only flip
/// its own flag. The iterator binding must disappear with the scan.
fn probe<'a>(
    initial: &Stmt,
    scan: &'a StmtFor,
    flag: &str,
    input: &str,
    hidden: &[String],
) -> Option<(&'a str, bool)> {
    let (name, Expr::BooleanLiteral(default)) = assignment(initial)? else {
        return None;
    };
    let item = scan.target.as_name_expr()?.id.as_str();
    let values = match scan.iter.as_ref() {
        Expr::List(list) => &list.elts,
        Expr::Tuple(tuple) => &tuple.elts,
        _ => return None,
    };
    let [Stmt::If(test)] = scan.body.as_slice() else {
        return None;
    };
    let [change] = test.body.as_slice() else {
        return None;
    };
    let (target, Expr::BooleanLiteral(update)) = assignment(change)? else {
        return None;
    };
    let call = match test.test.as_ref() {
        Expr::UnaryOp(negated) if default.value && negated.op == UnaryOp::Not => {
            negated.operand.as_call_expr()?
        }
        Expr::Call(call) if !default.value => call,
        _ => return None,
    };
    let [Expr::Name(subject), Expr::Name(key)] = call.arguments.args.as_ref() else {
        return None;
    };
    (name == flag
        && target == flag
        && update.value != default.value
        && !scan.is_async
        && scan.orelse.is_empty()
        && test.elif_else_clauses.is_empty()
        && values.len() >= 2
        && values.iter().all(Expr::is_literal_expr)
        && hidden.iter().any(|n| n == item)
        && subject.id == input
        && key.id == item
        && call.arguments.keywords.is_empty())
    .then_some((call.func.as_name_expr()?.id.as_str(), default.value))
}

/// Both scans run to completion before the caller picks a branch.
/// Keep the two flags in that order even if their names sort differently.
pub(super) fn paired_flags(suite: &[Stmt], choice: &StmtIf, op: &mut Operation) -> Option<()> {
    let ([first, Stmt::For(left), second, Stmt::For(right)], [input]) =
        (suite, op.inputs.as_slice())
    else {
        return None;
    };
    let a = choice.test.as_name_expr()?.id.as_str();
    let next = choice.elif_else_clauses.first()?.test.as_ref()?;
    let b = next.as_name_expr()?.id.as_str();
    if a == b
        || op.outputs.len() != 2
        || !op.outputs.iter().all(|name| name == a || name == b)
        || ComparableExpr::from(left.iter.as_ref()) == ComparableExpr::from(right.iter.as_ref())
        || probe(first, left, a, input, &op.hidden)? != probe(second, right, b, input, &op.hidden)?
    {
        return None;
    }
    if op.outputs[0] != a {
        op.outputs.swap(0, 1);
    }
    op.complete_scans = true;
    Some(())
}

pub(super) fn lookup(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let (Some(run @ [Stmt::For(scan), finish]), [item], [out]) =
        (siblings(body, split), hidden, split.outputs.as_slice())
    else {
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
        && !any_over_body(run, writes)
        && inputs(&found.test).any(|name| name == item)
        && assignment(finish).is_some_and(|(name, value)| {
            name == out && !value.is_name_expr() && inputs(value).any(|n| n == item)
        })
}

/// Equalities must compare the same two records throughout. Require
/// derived collections on both sides, not just a short list of fields.
pub(super) fn duplicate_check(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let (Some(run @ [Stmt::For(scan)]), [item]) = (siblings(body, split), hidden) else {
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
        || any_over_body(run, writes)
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
        let mut peers = inputs(right).filter(|n| split.inputs.iter().any(|input| n == input));
        let Some(peer) = peers.next() else {
            return false;
        };
        if peers.next().is_some()
            || pair.ops.as_ref() != [CmpOp::Eq]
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
