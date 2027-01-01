//! Move local functions together with the lines that need them.
//!
//! Either a branch builds one function and nothing else leaves the range, or
//! the range also has the code that calls its functions.
use super::{super::safety::counts_callers, inputs, related::top_level, Dataflow, Returns, Split};
use crate::functions::skip_docstring;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Expr, Stmt};
use ruff_text_size::{Ranged, TextRange};
use std::collections::HashSet;

/// Find the local functions of a range and what it calls by name.
#[derive(Default)]
struct Names<'a> {
    defined: HashSet<&'a str>,
    called: HashSet<&'a str>,
}

impl<'a> Visitor<'a> for Names<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if let Stmt::FunctionDef(function) = stmt {
            // What the function calls later says nothing about this range.
            self.defined.insert(function.name.as_str());
            return;
        }
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Call(call) = expr {
            if let Expr::Name(name) = call.func.as_ref() {
                self.called.insert(name.id.as_str());
            }
        }
        visitor::walk_expr(self, expr);
    }
}

/// Look for calls that depend on who called, also inside of local functions.
#[derive(Default)]
struct Callers(bool);

impl<'a> Visitor<'a> for Callers {
    fn visit_expr(&mut self, expr: &'a Expr) {
        self.0 |= matches!(expr, Expr::Call(call) if counts_callers(call));
        visitor::walk_expr(self, expr);
    }
}

/// Find the code of a function without its docstring.
pub(super) fn cover(body: &[Stmt]) -> Option<TextRange> {
    let body = skip_docstring(body);
    Some(body.first()?.range().cover(body.last()?.range()))
}

fn binds(stmt: &Stmt) -> bool {
    matches!(
        stmt,
        Stmt::Assign(_) | Stmt::AnnAssign(_) | Stmt::FunctionDef(_) | Stmt::If(_)
    )
}

/// Check that every path through a branch ends by defining `name`.
fn builds(choice: &Stmt, name: &str) -> bool {
    let Stmt::If(choice) = choice else {
        return false;
    };
    let ends = |suite: &[Stmt]| matches!(suite.last(), Some(Stmt::FunctionDef(f)) if f.name.as_str() == name);
    choice
        .elif_else_clauses
        .last()
        .is_some_and(|last| last.test.is_none())
        && ends(&choice.body)
        && choice.elif_else_clauses.iter().all(|c| ends(&c.body))
}

/// List the local functions that a range owns completely.
pub(super) fn owned(body: &[Stmt], flow: &Dataflow, split: &Split) -> Option<Vec<String>> {
    if split.returns != Returns::Never
        || split.raises
        || split.inputs.is_empty()
        || split.outputs.len() > 1
        || !split.updated.is_empty()
    {
        return None;
    }
    let (run, after) = top_level(body, split)?;
    let (last, setup) = run.split_last()?;
    if !setup.iter().all(binds) {
        return None;
    }
    let mut callers = Callers::default();
    callers.visit_body(run);
    if callers.0 {
        return None;
    }
    let mut names = Names::default();
    names.visit_body(setup);
    let mut end = Names::default();
    end.visit_stmt(last);
    let is_built = match split.outputs.as_slice() {
        [name] if builds(last, name) => {
            let Stmt::If(choice) = last else {
                return None;
            };
            // The caller must not need the same decision again.
            let is_decided = inputs(&choice.test).all(|read| {
                !split.inputs.iter().any(|it| it == read)
                    || flow.parameters.iter().any(|id| flow.names[id] == read)
            });
            // A function that only builds this one is already the helper.
            let is_factory = matches!(after, [Stmt::Return(exit)] if matches!(exit.value.as_deref(), Some(Expr::Name(it)) if it.id == *name));
            is_decided && !is_factory && names.defined.is_empty() && end.defined.len() == 1
        }
        _ => false,
    };
    let is_used = !names.defined.is_empty()
        && matches!(last, Stmt::For(_) | Stmt::While(_))
        && end.defined.is_empty()
        && !names.defined.is_disjoint(&end.called)
        && names
            .defined
            .iter()
            .all(|name| split.moved.iter().any(|it| it == name));
    if !is_built && !is_used {
        return None;
    }
    let mut functions: Vec<_> = names
        .defined
        .union(&end.defined)
        .map(|&name| name.to_owned())
        .collect();
    functions.sort();
    Some(functions)
}
