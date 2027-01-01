//! Count the names that a reader of the caller has to keep in mind.
use super::super::{Dataflow, Event, Module, Operation};
use super::Lines;
use crate::functions::imported_name;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Alias, ExceptHandler, Expr, Pattern, Stmt, StmtFunctionDef};
use ruff_text_size::{Ranged, TextRange};
use std::collections::{BTreeMap, BTreeSet};

/// Where a function mentions each of its own variables.
pub(super) struct Caller<'a> {
    parameters: BTreeSet<&'a str>,
    /// The line of every mention, by the name of the variable.
    lines: BTreeMap<&'a str, Vec<usize>>,
}

impl<'a> Caller<'a> {
    pub(super) fn new(module: &Module<'a>, node: &'a StmtFunctionDef, flow: &'a Dataflow) -> Self {
        let parameters: BTreeSet<_> = flow
            .parameters
            .iter()
            .map(|id| flow.names[id].as_str())
            .collect();
        let mut locals = parameters.clone();
        locals.extend(flow.steps.iter().filter_map(|step| match step.event {
            Event::Write(id) if !flow.shared.contains(id) => Some(flow.names[id].as_str()),
            _ => None,
        }));
        let mut mentions = Mentions::default();
        mentions.visit_body(&node.body);
        let mut lines: BTreeMap<_, Vec<_>> = BTreeMap::new();
        for (name, range) in mentions.0 {
            if let Some(&name) = locals.get(name) {
                let line = module.line(range.start());
                lines.entry(name).or_default().push(line);
            }
        }
        Self { parameters, lines }
    }

    /// Get the local names that are left once every helper of `plan` exists.
    ///
    /// The signature keeps all parameters. Any other name is only gone if no
    /// line that stays mentions it, and no call passes it in or out.
    pub(super) fn find_names(&self, plan: &[Operation]) -> BTreeSet<&'a str> {
        let stays = |line: &usize| {
            !plan.iter().any(|op| {
                (op.start..=op.end).contains(line)
                    && !op
                        .reorder
                        .as_ref()
                        .is_some_and(|reorder| reorder.lines.contains(*line))
            })
        };
        let mut names = self.parameters.clone();
        names.extend(
            self.lines
                .iter()
                .filter(|(_, lines)| lines.iter().any(stays))
                .map(|(name, _)| *name),
        );
        names.extend(plan.iter().flat_map(|op| self.find_passed(op)));
        names
    }

    /// Check if a helper without the lines of `moved` is worth asking for.
    ///
    /// It can only take lines from `within`. So it has to be possible that it
    /// hides a name which the caller still mentions. A local also has to tie
    /// both sides together, or `moved` is not what keeps them apart. This is
    /// much faster than to ask the planner.
    pub(super) fn is_split_by(&self, left: &BTreeSet<&str>, within: Lines, moved: Lines) -> bool {
        let mut locals = self
            .lines
            .iter()
            .filter(|(name, _)| !self.parameters.contains(*name));
        let could_hide = locals.clone().any(|(name, lines)| {
            left.contains(name)
                && lines
                    .iter()
                    .all(|line| within.contains(*line) && !moved.contains(*line))
        });
        could_hide
            && locals.any(|(_, lines)| {
                let has = |start, end| lines.iter().any(|line| (start..end).contains(line));
                has(within.start, moved.start) && has(moved.end + 1, within.end + 1)
            })
    }

    /// Check if code outside of `block` mentions any of `names`.
    pub(super) fn is_mentioned_outside(&self, names: &[String], block: Lines) -> bool {
        names
            .iter()
            .filter_map(|name| self.lines.get(name.as_str()))
            .flatten()
            .any(|line| !block.contains(*line))
    }

    /// Get the local names in the statement that calls a helper.
    fn find_passed(&self, op: &Operation) -> BTreeSet<&'a str> {
        // A store that stays in the caller names its target there too.
        let kept = op.assignment.as_ref().map(|write| write.target.as_str());
        let words = kept
            .into_iter()
            .chain(op.caller_append.as_deref())
            .flat_map(|code| code.split(|c: char| !c.is_alphanumeric() && c != '_'));
        op.inputs
            .iter()
            .chain(&op.outputs)
            .map(String::as_str)
            .chain(words)
            .filter_map(|name| self.lines.get_key_value(name))
            .map(|(name, _)| *name)
            .collect()
    }
}

/// Every place that spells out a variable, including those in nested functions.
#[derive(Default)]
struct Mentions<'a>(Vec<(&'a str, TextRange)>);

impl<'a> Visitor<'a> for Mentions<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        let name = match stmt {
            Stmt::FunctionDef(node) => Some(&node.name),
            Stmt::ClassDef(node) => Some(&node.name),
            _ => None,
        };
        self.0
            .extend(name.map(|name| (name.as_str(), name.range())));
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Name(name) = expr {
            self.0.push((name.id.as_str(), name.range()));
        }
        visitor::walk_expr(self, expr);
    }

    fn visit_alias(&mut self, alias: &'a Alias) {
        self.0.push((imported_name(alias), alias.range()));
    }

    fn visit_except_handler(&mut self, handler: &'a ExceptHandler) {
        let ExceptHandler::ExceptHandler(details) = handler;
        self.0.extend(
            details
                .name
                .iter()
                .map(|name| (name.as_str(), name.range())),
        );
        visitor::walk_except_handler(self, handler);
    }

    fn visit_pattern(&mut self, pattern: &'a Pattern) {
        let name = match pattern {
            Pattern::MatchAs(node) => node.name.as_ref(),
            Pattern::MatchStar(node) => node.name.as_ref(),
            Pattern::MatchMapping(node) => node.rest.as_ref(),
            _ => None,
        };
        self.0
            .extend(name.map(|name| (name.as_str(), name.range())));
        visitor::walk_pattern(self, pattern);
    }
}
