//! Keep the final store in the caller, after evaluating the entire RHS.
use super::{assignment, scope::ScopeBarriers, CallerAssignment, Dataflow, Split, Syntax};
use ruff_python_ast::{Expr, Stmt, StmtFor};
use ruff_text_size::{Ranged, TextRange, TextSize};
use std::collections::HashMap;

/// Ruff excludes redundant parentheses from expression ranges. If they
/// enabled implicit line continuation, restore it in the suggested return.
fn expression(source: &str, range: TextRange) -> String {
    let text = &source[range];
    if text.contains('\n') {
        format!("({text})")
    } else {
        text.to_owned()
    }
}

#[derive(Default)]
pub(super) struct Stores<'a>(HashMap<TextSize, &'a StmtFor>);

impl<'a> Stores<'a> {
    pub(super) fn record(&mut self, node: &'a StmtFor) {
        if let [.., previous, Stmt::Assign(store)] = node.body.as_slice() {
            if matches!(store.targets.as_slice(), [Expr::Subscript(_)]) {
                self.0.insert(previous.end(), node);
            }
        }
    }

    /// Match a complete calculation of one item after any loop guards.
    /// Use the smaller split's dataflow for the helper arguments. Check
    /// both ends against scope restrictions before including the RHS.
    pub(super) fn finish(
        &self,
        syntax: &Syntax,
        barriers: &ScopeBarriers,
        flow: &Dataflow,
        source: &str,
        split: &Split,
    ) -> Option<(TextRange, CallerAssignment)> {
        let node = self.0.get(&split.range.end())?;
        let [output] = split.outputs.as_slice() else {
            return None;
        };
        let Expr::Tuple(pair) = node.target.as_ref() else {
            return None;
        };
        let [Expr::Name(index), Expr::Name(item)] = pair.elts.as_slice() else {
            return None;
        };
        let [.., Stmt::Assign(store)] = node.body.as_slice() else {
            return None;
        };
        let target = store.targets.first()?.as_subscript_expr()?;
        let owner = target.value.as_name_expr()?.id.as_str();
        let rhs = store.value.as_call_expr()?;
        let range = split.range.cover(store.range());
        if node.is_async
            || !split.updated.is_empty()
            || split.moved.len() < 2
            || !split.inputs.iter().any(|n| n == item.id.as_str())
            || split
                .inputs
                .iter()
                .any(|n| n == owner || n == index.id.as_str())
            || split
                .moved
                .iter()
                .any(|n| n == owner || n == index.id.as_str())
            // The helper keeps the intermediate output. The caller still
            // needs the object whose indexed element it replaces.
            || output == owner
            || target.slice.as_name_expr()?.id != index.id
            || !syntax.confined(output, range)
            || !matches!(rhs.arguments.args.as_ref(), [Expr::Name(arg)] if arg.id.as_str()==output)
            || !rhs.arguments.keywords.is_empty()
            || crate::dataflow::has_assignment(&store.value)
            || syntax.recursive.iter().any(|call| rhs.range().contains_range(*call))
        {
            return None;
        }
        let before = node
            .body
            .partition_point(|stmt| stmt.end() <= split.range.start());
        if !node.body[..before].iter().all(|s| {
            matches!(s, Stmt::If(branch) if branch.elif_else_clauses.is_empty()
                && matches!(branch.body.as_slice(),[Stmt::Break(_) | Stmt::Continue(_)]))
        }) {
            return None;
        }
        // No extra local reads may be introduced by moving the final call.
        let callee = match rhs.func.as_ref() {
            Expr::Attribute(method) => match method.value.as_ref() {
                Expr::Call(init)
                    if init.arguments.keywords.is_empty()
                        && init.arguments.args.iter().all(Expr::is_literal_expr) =>
                {
                    init.func.as_name_expr()?
                }
                Expr::Name(value) => value,
                _ => return None,
            },
            Expr::Name(func) => func,
            _ => return None,
        };
        if flow.names.iter().any(|n| n == callee.id.as_str())
            && !split.inputs.iter().any(|n| n == callee.id.as_str())
        {
            return None;
        }
        let mut extended = split.clone();
        extended.range = range;
        // The output stays in the helper now, so the object it may hold does too.
        let cleans_up = flow
            .self_cleaning
            .iter()
            .any(|it| it.ends_early(range, &[]));
        if cleans_up || barriers.excludes(&extended) {
            return None;
        }
        Some((
            range,
            CallerAssignment {
                target: expression(source, target.range()),
                value: expression(source, store.value.range()),
            },
        ))
    }
}

/// Finalizing a numeric accumulator belongs with its loop. Keep the
/// attribute assignment alongside the caller's other stores. Preserve
/// repeated field reads by passing the owner, not a precomputed attribute.
pub(super) fn field_total(
    body: &[Stmt],
    syntax: &Syntax,
    barriers: &ScopeBarriers,
    source: &str,
    split: &Split,
) -> Option<(TextRange, CallerAssignment)> {
    let [output] = split.outputs.as_slice() else {
        return None;
    };
    let (run @ [init, .., Stmt::For(scan)], [Stmt::Assign(store), ..]) =
        super::related::top_level(body, split)?
    else {
        return None;
    };
    let (name, initial) = assignment(init)?;
    let Stmt::AugAssign(add) = scan.body.last()? else {
        return None;
    };
    let [Expr::Attribute(field)] = store.targets.as_slice() else {
        return None;
    };
    let owner = field.value.as_name_expr()?.id.as_str();
    let scale = store.value.as_bin_op_expr()?;
    let range = split.range.cover(store.range());
    if name != output
        || !initial.is_number_literal_expr()
        || !scan.orelse.is_empty()
        || !super::scope::simple_target(&scan.target)
        || ruff_python_ast::helpers::any_over_body(run, super::mutation::writes)
        || add.target.as_name_expr()?.id.as_str() != output
        || scale.left.as_name_expr()?.id.as_str() != output
        || !scale.right.is_number_literal_expr()
        || !split.inputs.iter().any(|n| n == owner)
        || !split.updated.is_empty()
        || split.moved.len() < 2
        || !syntax.confined(output, range)
    {
        return None;
    }
    let mut extended = split.clone();
    extended.range = range;
    if barriers.excludes(&extended) {
        return None;
    }
    Some((
        range,
        CallerAssignment {
            target: expression(source, field.range()),
            value: expression(source, store.value.range()),
        },
    ))
}
