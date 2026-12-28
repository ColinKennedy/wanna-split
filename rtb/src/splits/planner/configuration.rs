//! An external setting can contain a whole selection policy in one expression.
use super::Split;
use ruff_python_ast::{BoolOp, Expr, Stmt};
use ruff_text_size::Ranged;

fn root(mut value: &Expr) -> Option<&str> {
    while let Expr::Attribute(attr) = value {
        value = &attr.value;
    }
    Some(value.as_name_expr()?.id.as_str())
}

/// Require both an item method and a keyed lookup. Every other condition
/// must still describe the same item, with no dynamic keys or arguments.
fn filters(tests: &[Expr], item: &str) -> bool {
    let mut method = false;
    let mut lookup = false;
    for test in tests {
        let clauses = match test {
            Expr::BoolOp(op) if op.op == BoolOp::And => op.values.as_slice(),
            _ => std::slice::from_ref(test),
        };
        for clause in clauses {
            let value = match clause {
                Expr::Compare(cmp) if matches!(cmp.comparators.as_ref(), [other] if other.is_literal_expr()) => {
                    cmp.left.as_ref()
                }
                _ => clause,
            };
            match value {
                Expr::Call(call)
                    if call.func.is_attribute_expr()
                        && root(&call.func) == Some(item)
                        && call.arguments.args.iter().all(Expr::is_literal_expr)
                        && call.arguments.keywords.is_empty() =>
                {
                    method = true
                }
                Expr::Subscript(index)
                    if root(&index.value) == Some(item) && index.slice.is_literal_expr() =>
                {
                    lookup = true
                }
                Expr::Attribute(_) if root(value) == Some(item) => {}
                _ => return false,
            }
        }
    }
    method && lookup
}

pub(super) fn setup(body: &[Stmt], split: &Split) -> bool {
    if !split.inputs.is_empty()
        || !split.outputs.is_empty()
        || !split.moved.is_empty()
        || !split.updated.is_empty()
    {
        return false;
    }
    let [Stmt::Assign(assign), first, second, ..] = crate::functions::skip_docstring(body) else {
        return false;
    };
    if assign.range() != split.range
        || ![first, second]
            .iter()
            .any(|s| matches!(s, Stmt::If(_) | Stmt::Try(_) | Stmt::For(_)))
    {
        return false;
    }
    let ([target @ Expr::Attribute(_)], Expr::ListComp(list)) =
        (assign.targets.as_slice(), assign.value.as_ref())
    else {
        return false;
    };
    let [clause] = list.generators.as_slice() else {
        return false;
    };
    let (Some(owner), Some(source), Expr::Name(binding)) =
        (root(target), root(&clause.iter), &clause.target)
    else {
        return false;
    };
    let item = binding.id.as_str();
    !clause.is_async
        && owner != source
        && owner != item
        && source != item
        && list.elt.is_attribute_expr()
        && root(&list.elt) == Some(item)
        && filters(&clause.ifs, item)
}
