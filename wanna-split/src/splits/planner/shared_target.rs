//! Move a whole `if` whose branches all change the same object.
use super::{siblings, Returns, Split};
use ruff_python_ast::statement_visitor::{self, StatementVisitor};
use ruff_python_ast::{Expr, Stmt};
use std::collections::HashSet;

/// Find the name at the start of `name.field[key]`.
fn root(expr: &Expr) -> Option<&str> {
    match expr {
        Expr::Name(name) => Some(name.id.as_str()),
        Expr::Attribute(node) => root(&node.value),
        Expr::Subscript(node) => root(&node.value),
        _ => None,
    }
}

/// The names of the objects that a branch stores into or calls a method on.
#[derive(Default)]
struct Targets<'a>(HashSet<&'a str>);

impl<'a> Targets<'a> {
    fn add(&mut self, target: &'a Expr) {
        if target.is_attribute_expr() || target.is_subscript_expr() {
            self.0.extend(root(target));
        }
    }
}

impl<'a> StatementVisitor<'a> for Targets<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::Assign(node) => node.targets.iter().for_each(|it| self.add(it)),
            Stmt::AugAssign(node) => self.add(&node.target),
            Stmt::Expr(node) => {
                if let Expr::Call(call) = node.value.as_ref() {
                    self.add(&call.func);
                }
            }
            Stmt::FunctionDef(_) | Stmt::ClassDef(_) => {}
            _ => statement_visitor::walk_stmt(self, stmt),
        }
    }
}

fn targets(suite: &[Stmt]) -> HashSet<&str> {
    let mut targets = Targets::default();
    targets.visit_body(suite);
    targets.0
}

/// Name the input that every branch changes.
pub(super) fn find(body: &[Stmt], split: &Split, hidden: &[String]) -> Option<String> {
    let [Stmt::If(choice)] = siblings(body, split)? else {
        return None;
    };
    if split.returns != Returns::Never
        || split.raises
        || !split.outputs.is_empty()
        || split.inputs.len() > 3
        || hidden.len() < 2
        || choice
            .elif_else_clauses
            .last()
            .is_none_or(|last| last.test.is_some())
    {
        return None;
    }
    let first = targets(&choice.body);
    let others: Vec<_> = choice
        .elif_else_clauses
        .iter()
        .map(|clause| targets(&clause.body))
        .collect();
    split
        .inputs
        .iter()
        .find(|name| {
            first.contains(name.as_str()) && others.iter().all(|it| it.contains(name.as_str()))
        })
        .cloned()
}
