//! A callback left in the caller may see any subsequent binding of a free name.
use super::{Ownership, Split};
use crate::splits::planner::products;
use ruff_python_ast::{
    visitor::{self, Visitor},
    Expr, ExprLambda,
};
use ruff_text_size::Ranged;
use std::collections::HashSet;

#[derive(Default)]
pub(super) struct Lambdas<'a> {
    callbacks: Vec<&'a ExprLambda>,
    names: HashSet<&'a str>,
    parameters: Vec<&'a str>,
}

impl<'a> Lambdas<'a> {
    pub(super) fn record(&mut self, callback: &'a ExprLambda) {
        self.callbacks.push(callback);
        let enclosing = self.parameters.len();
        if let Some(params) = &callback.parameters {
            self.parameters
                .extend(params.iter().map(|p| p.name().as_str()));
        }
        self.visit_expr(&callback.body);
        self.parameters.truncate(enclosing);
    }

    pub(super) fn captures(&self, name: &str) -> bool {
        self.names.contains(name)
    }

    pub(super) fn excludes(&self, split: &Split, ownership: Ownership) -> bool {
        if self.callbacks.is_empty() {
            return false;
        }
        if self.callbacks.iter().any(|cb| {
            split.range.contains_range(cb.range()) && ownership != Ownership::Printed(cb.range())
        }) {
            return true;
        }
        // The partition check verifies that this exact callback follows
        // the split and reads one of its two outputs in the caller.
        if ownership == Ownership::Partition {
            return !matches!(self.callbacks.as_slice(), [only] if products::capture(only).is_some());
        }
        split
            .moved
            .iter()
            .chain(&split.inputs)
            .chain(&split.outputs)
            .any(|name| self.captures(name))
    }
}

impl<'a> Visitor<'a> for Lambdas<'a> {
    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Name(n) => {
                if !self.parameters.contains(&n.id.as_str()) {
                    self.names.insert(n.id.as_str());
                }
            }
            Expr::Lambda(inner) => {
                // Nested defaults run when the outer callback is called,
                // before the inner callback's own parameters take effect.
                if let Some(params) = &inner.parameters {
                    self.visit_parameters(params);
                }
                self.record(inner);
            }
            _ => visitor::walk_expr(self, expr),
        }
    }
}
