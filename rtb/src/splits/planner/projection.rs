//! A loop can ask for a new value without handing the helper its write target.
//! Keep the store at the original iteration, after evaluating the entire RHS.
use super::{scope::ScopeBarriers, Dataflow, IndexedAssignment, Split, Syntax};
use ruff_python_ast::{Expr, Stmt, StmtFor};
use ruff_text_size::{Ranged, TextRange, TextSize};
use std::collections::HashMap;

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
    ) -> Option<(TextRange, IndexedAssignment)> {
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
        if barriers.excludes(&extended) {
            return None;
        }
        Some((
            range,
            IndexedAssignment {
                target: source[target.range()].to_owned(),
                value: source[store.value.range()].to_owned(),
            },
        ))
    }
}
