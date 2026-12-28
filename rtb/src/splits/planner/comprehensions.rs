//! Two eager stages can hide work even when the intermediate collection
//! has no name. Require an actual dependence on each loop variable.
use super::{assignment, inputs, mutation::has_write, siblings, Returns, Split};
use ruff_python_ast::{helpers::any_over_expr, Expr, ExprListComp, Stmt};

fn reads(expr: &Expr, target: &Expr) -> bool {
    matches!(target, Expr::Name(n) if inputs(expr).any(|id| id == n.id.as_str()))
}

/// An inner list finishes producing pairs before the outer constructor
/// sees the first one. Both sides of each pair have to be used.
fn staged_map(list: &ExprListComp, source: &str) -> bool {
    let [outer] = list.generators.as_slice() else {
        return false;
    };
    let (Expr::Tuple(pair), Expr::ListComp(pairs)) = (&outer.target, &outer.iter) else {
        return false;
    };
    let ([inner], Expr::Tuple(values)) = (pairs.generators.as_slice(), pairs.elt.as_ref()) else {
        return false;
    };
    !outer.is_async
        && !inner.is_async
        && matches!(pair.elts.as_slice(), [Expr::Name(a), Expr::Name(b)] if a.id != b.id)
        && values.elts.len() == 2
        && inputs(&inner.iter).any(|n| n == source)
        && values.elts.iter().all(|e| reads(e, &inner.target))
        && values.elts.iter().any(Expr::is_call_expr)
        && list.elt.is_call_expr()
        && pair.elts.iter().all(|target| reads(&list.elt, target))
}

/// The result reshapes a collection. Each outer iteration determines
/// an inner source, whose elements are flattened by a second loop.
fn reshapes(value: &Expr, extent: &str) -> bool {
    let Expr::ListComp(groups) = value else {
        return false;
    };
    let ([outer], Expr::ListComp(items)) = (groups.generators.as_slice(), groups.elt.as_ref())
    else {
        return false;
    };
    let [group, item] = items.generators.as_slice() else {
        return false;
    };
    !outer.is_async
        && !group.is_async
        && !item.is_async
        && inputs(&outer.iter).any(|n| n == extent)
        && reads(&group.iter, &outer.target)
        && reads(&item.iter, &group.target)
        && reads(&items.elt, &item.target)
}

pub(super) fn staged(body: &[Stmt], split: &Split) -> bool {
    let [source] = split.inputs.as_slice() else {
        return false;
    };
    if !split.updated.is_empty() || split.raises {
        return false;
    }
    match (siblings(body, split), split.returns) {
        (Some([step]), Returns::Never) if split.moved.is_empty() => {
            let (Some((output, expr)), [result]) = (assignment(step), split.outputs.as_slice())
            else {
                return false;
            };
            output == result
                && !has_write(expr)
                && matches!(expr, Expr::ListComp(list) if staged_map(list, source))
        }
        (Some([init, Stmt::Return(ret)]), Returns::Always) if split.outputs.is_empty() => {
            let (Some((name, length)), [private], Some(value)) =
                (assignment(init), split.moved.as_slice(), &ret.value)
            else {
                return false;
            };
            name == private
                && length.is_call_expr()
                && !has_write(length)
                && inputs(length).any(|n| n == source)
                && value.is_call_expr()
                && !has_write(value)
                && any_over_expr(value, |v| reshapes(v, name))
        }
        _ => false,
    }
}
