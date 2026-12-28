//! A sentinel and the corresponding indexed result format can move
//! together. The caller still performs the lookup that defines the input.
use super::{assignment, Returns, Split};
use ruff_python_ast::{CmpOp, Expr, Number, Operator, Stmt, UnaryOp};
use ruff_text_size::Ranged;
use std::collections::HashSet;

fn sequence(value: &Expr) -> Option<&[Expr]> {
    match value {
        Expr::List(list) => Some(&list.elts),
        Expr::Tuple(tuple) => Some(&tuple.elts),
        _ => None,
    }
}

fn literal(value: &Expr) -> bool {
    value.is_literal_expr()
        || matches!(value, Expr::UnaryOp(op)
            if op.op == UnaryOp::USub && op.operand.is_number_literal_expr())
}

fn sentinel(value: &Expr, source: &str) -> bool {
    let Expr::Compare(test) = value else {
        return false;
    };
    let [other] = test.comparators.as_ref() else {
        return false;
    };
    matches!(test.left.as_ref(), Expr::Name(n) if n.id == source)
        && match test.ops.as_ref() {
            [CmpOp::Is] => other.is_none_literal_expr(),
            [CmpOp::Eq] => literal(other) || sequence(other).is_some_and(|s| s.iter().all(literal)),
            _ => false,
        }
}

fn integer(value: &Expr) -> Option<i64> {
    let Number::Int(number) = &value.as_number_literal_expr()?.value else {
        return None;
    };
    number.as_i64()
}

/// Recognize the expression in place. Both indexing and arithmetic can
/// dispatch to user code, so neither may be reordered or simplified.
fn offset_index(value: &Expr, source: &str) -> Option<i64> {
    let offset = value.as_bin_op_expr()?;
    let part = offset.left.as_subscript_expr()?;
    if !matches!(offset.op, Operator::Add | Operator::Sub)
        || integer(&offset.right)? == 0
        || part.value.as_name_expr()?.id != source
    {
        return None;
    }
    integer(&part.slice)
}

/// Each record needs at least one converted coordinate. Every other
/// field must be a constant or another distinct converted coordinate.
fn records(rows: &[Expr], source: &str) -> bool {
    let mut indexes = HashSet::new();
    rows.len() >= 2
        && rows.iter().all(|row| {
            let Some(fields) = sequence(row) else {
                return false;
            };
            let before = indexes.len();
            fields.len() >= 2
                && fields.iter().all(|field| {
                    literal(field) || offset_index(field, source).is_some_and(|i| indexes.insert(i))
                })
                && indexes.len() > before
        })
}

pub(super) fn result(body: &[Stmt], split: &Split) -> bool {
    let ([source], [flag]) = (split.inputs.as_slice(), split.moved.as_slice()) else {
        return false;
    };
    let [.., lookup, check, Stmt::If(guard), Stmt::Return(success)] = body else {
        return false;
    };
    let [Stmt::Return(missing)] = guard.body.as_slice() else {
        return false;
    };
    split.returns == Returns::Always
        && split.outputs.is_empty()
        && split.updated.is_empty()
        && check.start() == split.range.start()
        && success.end() == split.range.end()
        && assignment(lookup).is_some_and(|(n, value)| n == source && value.is_call_expr())
        && assignment(check).is_some_and(|(n, value)| n == flag && sentinel(value, source))
        && matches!(guard.test.as_ref(), Expr::Name(n) if n.id.as_str() == flag)
        && guard.elif_else_clauses.is_empty()
        && missing
            .value
            .as_deref()
            .and_then(sequence)
            .is_some_and(<[_]>::is_empty)
        && success
            .value
            .as_deref()
            .and_then(sequence)
            .is_some_and(|rows| records(rows, source))
}
