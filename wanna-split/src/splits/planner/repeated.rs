//! A repeated measurement may stay inside an otherwise connected operation.
//! Both calls must still execute in place, even when their arguments match.
use super::{Dataflow, Split, Statement, Syntax, Uses};
use ruff_python_ast::{Expr, Stmt, StmtFor};
use ruff_text_size::{Ranged, TextRange};
use std::collections::{HashMap, HashSet};

fn argument<'a>(expr: &'a Expr, function: &str) -> Option<&'a str> {
    let Expr::Call(call) = expr else { return None };
    let (Expr::Name(f), [Expr::Name(arg)]) = (call.func.as_ref(), call.arguments.args.as_ref())
    else {
        return None;
    };
    (f.id == function && call.arguments.keywords.is_empty()).then_some(arg.id.as_str())
}

#[derive(Default)]
pub(super) struct Calls<'a> {
    empty: HashSet<TextRange>,
    lengths: HashMap<TextRange, &'a str>,
    loops: HashMap<TextRange, &'a StmtFor>,
}

impl<'a> Calls<'a> {
    pub(super) fn record(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::Assign(assign) => {
                let value = assign.value.as_ref();
                if matches!(value, Expr::List(list) if list.elts.is_empty())
                    || matches!(value, Expr::Dict(dict) if dict.items.is_empty())
                {
                    self.empty.insert(stmt.range());
                } else if let Some(collection) = argument(value, "len") {
                    self.lengths.insert(stmt.range(), collection);
                }
            }
            Stmt::For(node) => {
                self.loops.insert(stmt.range(), node);
            }
            _ => {}
        }
    }

    /// Return the unused assignment's position and the expression that
    /// must still run at both sites when the loop moves.
    pub(super) fn measurement(
        &self,
        syntax: &Syntax,
        flow: &Dataflow,
        split: &Split,
        statements: &[&Statement],
        uses: &[Uses],
        hidden: &[String],
    ) -> Option<(usize, &'a str)> {
        let ([output], [init, measure, build]) = (split.outputs.as_slice(), statements) else {
            return None;
        };
        let collection = *self.lengths.get(&measure.range)?;
        let name = *syntax.assignments.get(&measure.range)?;
        let node = self.loops.get(&build.range)?;
        // The flow drops global reads, but retains parameters and local
        // shadows, including imports that have no name expression.
        let body = &uses[2];
        let local = |s: &str| body.touched.iter().any(|i| flow.names[i] == s);
        if !self.empty.contains(&init.range)
            || syntax.mentions.get(name)?.len() != 1
            || !hidden.iter().any(|s| s == name)
            || local("len")
            || !split.inputs.iter().any(|s| s == collection)
            || syntax.assignments.get(&init.range).copied() != Some(output.as_str())
            || !body.changed.iter().any(|i| flow.names[i] == *output)
            || body.written.iter().any(|i| flow.names[i] == *output)
        {
            return None;
        }
        let iterates = match node.iter.as_ref() {
            Expr::Name(n) => n.id == collection,
            iter => !local("enumerate") && argument(iter, "enumerate") == Some(collection),
        };
        // Only the two measurements and iteration may mention the collection.
        // Reject intervening stores, mutations and passing it elsewhere.
        let mentions = syntax
            .mentions
            .get(collection)?
            .iter()
            .filter(|at| split.range.contains_range(**at))
            .count();
        let output_uses = syntax.mentions.get(output.as_str())?;
        if !iterates || mentions != 3 || !tests_length(&node.body, collection, output_uses) {
            return None;
        }
        // A standalone call should build the fresh output, not perform
        // independent work alongside it.
        for call in syntax
            .discarded_calls
            .iter()
            .filter(|c| build.range.contains_range(c.range()))
        {
            let Expr::Attribute(method) = call.func.as_ref() else {
                return None;
            };
            if !matches!(method.value.as_ref(), Expr::Name(n) if n.id.as_str() == output) {
                return None;
            }
        }
        Some((1, collection))
    }
}

// Require the repeated measurement to affect control flow. A discarded
// call, log message or another unused assignment doesn't connect anything.
fn tests_length(body: &[Stmt], collection: &str, output: &[TextRange]) -> bool {
    body.iter().enumerate().any(|(i, stmt)| {
        let Stmt::If(branch) = stmt else { return false };
        if !matches!(branch.body.as_slice(), [Stmt::Continue(_) | Stmt::Break(_)])
            && !output.iter().any(|at| branch.range().contains_range(*at))
        {
            return false;
        }
        let mut test = branch.test.as_ref();
        if let (Expr::Name(flag), Some(Stmt::Assign(prev))) = (test, body[..i].last()) {
            if matches!(prev.targets.as_slice(), [Expr::Name(n)] if n.id == flag.id) {
                test = &prev.value;
            }
        }
        let is_length = |expr: &Expr| argument(expr, "len") == Some(collection);
        match test {
            Expr::Compare(cmp) => is_length(&cmp.left) || cmp.comparators.iter().any(is_length),
            _ => is_length(test),
        }
    })
}
