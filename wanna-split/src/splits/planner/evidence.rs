//! Let every range that can move compete on evidence.
//!
//! The rules beside this module each know one kind of operation. They say
//! nothing about most functions. Here a fitted weight for each of many facts
//! decides, so a range needs no name for its kind.
use super::{prepares_argument, Choice, Operation};
use crate::splits::safety::{own_names, Safety};
use crate::splits::*;
use crate::{dataflow, functions::find_functions};
use ruff_python_ast::token::Tokens;
use ruff_python_ast::{
    visitor::{self, Visitor},
    ExceptHandler, Expr, ExprCall, ExprLambda, Identifier, Stmt, StmtAssign, StmtClassDef,
    StmtFunctionDef,
};
use ruff_python_parser::parse_module;
use ruff_text_size::Ranged;
use std::collections::{HashMap, HashSet};

pub mod facts;
pub mod names;
mod repeats;
mod weights;

use facts::{last_step_credit, Kinds, Place, Proposal};
use repeats::Words;

#[derive(Default)]
struct Syntax<'a> {
    // Include references in enclosing conditions, even outside candidate blocks.
    mentions: HashMap<&'a str, Vec<TextRange>>,
    // Only plain assignments to one local can replace an incoming binding.
    assignments: HashMap<TextRange, &'a str>,
    guard_tests: HashMap<TextRange, TextRange>,
    diagnostics: Vec<TextRange>,
    receivers: HashSet<TextRange>,
    method_receivers: HashSet<TextRange>,
    // A store in a comprehension shadows a parameter without changing the
    // function's binding. Don't credit repeated uses of that spelling.
    bound: HashSet<&'a str>,
    stores: Vec<(&'a str, TextRange)>,
    calls: HashSet<TextRange>,
    loops: HashSet<TextRange>,
    loop_bodies: HashMap<TextRange, TextRange>,
    discarded_calls: Vec<&'a ExprCall>,
    argument_setup: HashSet<TextRange>,
    forwarding: HashSet<TextRange>,
    /// Assignments that only give new names to values, as in `a, b = c, d`.
    renames: HashSet<TextRange>,
    results: Results,
    function_name: Option<&'a str>,
    recursive: Vec<TextRange>,
    withs: Vec<TextRange>,
    /// The body of each `try`, with the names of the errors that it handles.
    guarded: Vec<(TextRange, Vec<&'a str>)>,
    raises: Vec<(TextRange, &'a str)>,
    nested_functions: Vec<(&'a str, TextRange)>,
    literal_defaults: HashSet<TextRange>,
}

/// Find each `return` that gives the caller a value. A nested function has
/// its own results.
#[derive(Default)]
struct Results(Vec<TextRange>);

impl<'a> Visitor<'a> for Results {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::FunctionDef(_) | Stmt::ClassDef(_) => {}
            Stmt::Return(ret) => {
                if !matches!(ret.value.as_deref(), None | Some(Expr::NoneLiteral(_))) {
                    self.0.push(ret.range());
                }
            }
            _ => visitor::walk_stmt(self, stmt),
        }
    }
}

fn raised_name(error: &Expr) -> Option<&str> {
    let error = error.as_call_expr().map_or(error, |call| &call.func);
    error.as_name_expr().map(|name| name.id.as_str())
}

fn handled_names(handler: &ExceptHandler) -> Vec<&str> {
    let ExceptHandler::ExceptHandler(handler) = handler;
    match handler.type_.as_deref() {
        Some(Expr::Tuple(errors)) => errors.elts.iter().filter_map(raised_name).collect(),
        Some(error) => raised_name(error).into_iter().collect(),
        None => vec![],
    }
}

fn is_rename(node: &StmtAssign) -> bool {
    let is_named = |one: &Expr| match one {
        Expr::Tuple(tuple) => tuple.elts.iter().all(Expr::is_name_expr),
        _ => one.is_name_expr(),
    };
    is_named(&node.value) && node.targets.iter().all(is_named)
}

impl Syntax<'_> {
    /// Check if the caller would be harder to follow without these lines,
    /// however well they read as a helper.
    fn explains_caller(&self, subject: &Subject, block: &Block, split: &Split) -> bool {
        let flow = subject.flow;
        let range = split.range;
        // Keep the recursive step visible with its stopping conditions.
        let is_recursive = self
            .recursive
            .iter()
            .any(|call| range.contains_range(*call));
        // A helper that gives back a function hides what the caller calls.
        let gives_function = self
            .nested_functions
            .iter()
            .any(|(name, at)| range.contains_range(*at) && split.outputs.iter().any(|n| n == name));
        // A few lines around or inside a `with` lose the reason for it.
        let is_part_of_with = self
            .withs
            .iter()
            .any(|with| with.contains_range(range) || range.contains_range(*with))
            && subject.source[range.to_std_range()].lines().count() < SHORT_WITH;
        // A `raise` that a handler right here catches is a jump to that handler.
        let hides_jump = self.guarded.iter().any(|(body, handled)| {
            body.contains_range(range)
                && self
                    .raises
                    .iter()
                    .any(|(at, name)| range.contains_range(*at) && handled.contains(name))
        });
        is_recursive
            || gives_function
            || hides_jump
            || is_part_of_with
            || is_whole_function(flow, block, split)
            || self.starts_unread(subject, block, range)
    }

    /// Check if nothing ever reads what the first statement gives. Only a plain
    /// default may come along with the branches that replace it.
    fn starts_unread(&self, subject: &Subject, block: &Block, range: TextRange) -> bool {
        let mut inside = block
            .statements
            .iter()
            .filter(|st| range.contains_range(st.range));
        let (Some(first), Some(second)) = (inside.next(), inside.next()) else {
            return false;
        };
        let written = Uses::new(subject.flow, first).written;
        !first.is_compound
            && !written.is_empty()
            && written
                .and(&subject.needed[second.steps[0].start])
                .is_empty()
            && !self.literal_defaults.contains(&first.range)
    }

    /// Drop each range that leaves behind the default of its own result, if the
    /// default can move too. `name = None` says little without the branches
    /// that replace it.
    fn keep_defaults(&self, flow: &Dataflow, pool: &mut Vec<Candidate>) {
        let ranges: HashSet<_> = pool.iter().map(|c| c.range).collect();
        pool.retain(|c| {
            let before = flow
                .blocks
                .iter()
                .flat_map(|b| b.statements.windows(2))
                .find(|pair| pair[1].range.start() == c.range.start())
                .map(|pair| pair[0].range);
            !before.is_some_and(|at| {
                self.literal_defaults.contains(&at)
                    && c.op
                        .outputs
                        .iter()
                        .any(|name| self.assignments.get(&at) == Some(&name.as_str()))
                    && ranges.contains(&at.cover(c.range))
            })
        });
    }

    fn confined(&self, name: &str, range: TextRange) -> bool {
        self.mentions
            .get(name)
            .is_some_and(|mentions| mentions.iter().all(|at| range.contains_range(*at)))
    }

    /// The caller keeps the argument but no longer needs to inspect it in
    /// several statements. Two uses help rank an existing candidate. To
    /// help justify a new one, a single parameter must reach three
    /// statements, saving at least two uses after paying for the argument.
    fn forwarded_parameters(
        &self,
        flow: &Dataflow,
        split: &Split,
        statements: &[&Statement],
        uses: &[Uses],
    ) -> (Vec<String>, usize) {
        let mut forwarded = Vec::new();
        let mut most_statements = 0;
        for name in &split.inputs {
            let Some(id) = flow.parameters.iter().find(|&id| flow.names[id] == *name) else {
                continue;
            };
            if self.bound.contains(name.as_str())
                || !self.confined(name, split.range)
                || uses.iter().any(|u| {
                    u.written.contains(id) || u.changed.contains(id) || u.deleted.contains(id)
                })
            {
                continue;
            }
            // Error details still belong to the interface, but they cannot
            // turn an otherwise single use into repeated work.
            let reads = self.mentions[name.as_str()].iter().filter(|at| {
                !self
                    .diagnostics
                    .iter()
                    .any(|message| message.contains_range(**at))
            });
            let count = statements
                .iter()
                .filter(|st| reads.clone().any(|at| st.range.contains_range(*at)))
                .count();
            if count >= 2 {
                forwarded.push(name.clone());
                most_statements = most_statements.max(count);
            }
        }
        (forwarded, most_statements)
    }

    /// Checks can belong to a computation without writing locals. Require
    /// the same parameter in each test and in the calculation it protects.
    /// Reading unrelated fields of one container or just mentioning a name
    /// in an error message does not connect the statements.
    fn guarded_prefix(
        &self,
        statements: &[&Statement],
        forwarded: &[String],
    ) -> Option<(usize, String)> {
        let count = statements
            .iter()
            .take_while(|st| self.guard_tests.contains_key(&st.range))
            .count();
        let (guards, producers) = statements.split_at(count);
        if count < 2
            || producers.is_empty()
            || !producers
                .iter()
                .all(|st| self.assignments.contains_key(&st.range))
        {
            return None;
        }
        let input = forwarded.iter().find(|name| {
            let reads = |range: TextRange| {
                self.mentions[name.as_str()]
                    .iter()
                    .any(|at| range.contains_range(*at) && !self.receivers.contains(at))
            };
            reads(producers[0].range) && guards.iter().all(|st| reads(self.guard_tests[&st.range]))
        })?;
        Some((count, input.clone()))
    }

    /// A local can be both an argument and the return value. Require one
    /// unconditional store at the very end, so the caller sees the incoming
    /// value until the computation succeeds, even if a call raises.
    fn rebinds_result(&self, flow: &Dataflow, statements: &[&Statement], split: &Split) -> bool {
        let [name] = split.outputs.as_slice() else {
            return false;
        };
        let Some(last) = statements.last() else {
            return false;
        };
        if split.updated != split.outputs
            || self.assignments.get(&last.range).copied() != Some(name.as_str())
        {
            return false;
        }
        // A method can mutate its receiver even when its result is used,
        // e.g. items = items.pop(). Don't classify that as a plain rebind.
        if self.mentions[name.as_str()]
            .iter()
            .any(|at| split.range.contains_range(*at) && self.method_receivers.contains(at))
        {
            return false;
        }
        let mut assigned = false;
        for st in statements {
            for step in &flow.steps[st.steps[0].clone()] {
                match step.event {
                    Event::Write(id) if split.inputs.contains(&flow.names[id]) => {
                        if assigned || st.range != last.range || flow.names[id] != *name {
                            return false;
                        }
                        assigned = true;
                    }
                    Event::Change(_) | Event::Delete(_) | Event::Expire(_) => return false,
                    _ => {}
                }
            }
        }
        assigned
    }

    /// A loop needs evidence of work beyond calculating unused locals.
    /// With four inputs, require one to be a callback consuming the loop's
    /// work. It still appears in the interface and incurs its full cost.
    fn dispatches(&self, last: TextRange, split: &Split, hidden: &[String]) -> bool {
        let Some(body) = self.loop_bodies.get(&last) else {
            return false;
        };
        let mut calls = self
            .discarded_calls
            .iter()
            .filter(|c| body.contains_range(c.range()));
        let Some(call) = calls.next() else {
            return false;
        };
        if split.inputs.len() <= 3 {
            return true;
        }
        let Expr::Name(callee) = call.func.as_ref() else {
            return false;
        };
        let name = callee.id.as_str();
        calls.next().is_none()
            && split.inputs.iter().any(|input| input == name)
            && self.mentions[name]
                .iter()
                .all(|at| !split.range.contains_range(*at) || *at == callee.range())
            && hidden.iter().any(|local| {
                let uses = &self.mentions[local.as_str()];
                uses.iter().all(|at| last.contains_range(*at))
                    && uses
                        .iter()
                        .any(|at| call.arguments.range().contains_range(*at))
            })
    }

    /// Moving a single range that covers this span leaves only argument
    /// setup, aliases and a direct return. Two separate calls can still
    /// leave a meaningful sequence, so check each extraction individually.
    fn substantive_span(
        &self,
        statements: impl DoubleEndedIterator<Item = TextRange> + Clone,
    ) -> Option<TextRange> {
        let first = statements
            .clone()
            .find(|r| !self.argument_setup.contains(r))?;
        let last = statements.rev().find(|r| !self.forwarding.contains(r))?;
        (first.start() <= last.start()).then(|| first.cover(last))
    }
}

impl<'a> Syntax<'a> {
    /// Add the names that nested code takes from this function. Its own names
    /// and statements never belong to a range here.
    fn absorb(&mut self, nested: Self, own: &HashSet<String>) {
        for (name, places) in nested.mentions {
            if !own.contains(name) {
                self.mentions.entry(name).or_default().extend(places);
            }
        }
        self.receivers.extend(nested.receivers);
        self.method_receivers.extend(nested.method_receivers);
    }

    fn visit_nested_function(&mut self, node: &'a StmtFunctionDef) {
        for decorator in &node.decorator_list {
            self.visit_decorator(decorator);
        }
        self.visit_parameters(&node.parameters);
        if let Some(returns) = &node.returns {
            self.visit_annotation(returns);
        }
        self.declare(&node.name);
        let mut nested = Self::default();
        nested.visit_body(&node.body);
        self.absorb(nested, &own_names(&dataflow::trace(node)));
    }

    /// Methods cannot see the variables of their class, so treat every name in
    /// it as one of this function.
    fn visit_nested_class(&mut self, node: &'a StmtClassDef) {
        for decorator in &node.decorator_list {
            self.visit_decorator(decorator);
        }
        if let Some(arguments) = &node.arguments {
            self.visit_arguments(arguments);
        }
        self.declare(&node.name);
        let mut nested = Self::default();
        nested.visit_body(&node.body);
        self.absorb(nested, &HashSet::new());
    }

    fn visit_lambda(&mut self, node: &'a ExprLambda) {
        let mut own = HashSet::new();
        if let Some(parameters) = node.parameters.as_deref() {
            self.visit_parameters(parameters);
            own.extend(parameters.iter().map(|p| p.name().to_string()));
        }
        let mut nested = Self::default();
        nested.visit_expr(&node.body);
        self.absorb(nested, &own);
    }

    fn declare(&mut self, name: &'a Identifier) {
        self.bound.insert(name.as_str());
        self.mentions
            .entry(name.as_str())
            .or_default()
            .push(name.range());
    }
}

impl<'a> Visitor<'a> for Syntax<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::Assign(a) => {
                if is_rename(a) {
                    self.renames.insert(stmt.range());
                }
                if matches!(a.value.as_ref(), Expr::Call(_)) {
                    self.calls.insert(stmt.range());
                }
                if let [Expr::Name(target)] = a.targets.as_slice() {
                    self.assignments.insert(stmt.range(), target.id.as_str());
                    if a.value.is_literal_expr() {
                        self.literal_defaults.insert(stmt.range());
                    }
                    if prepares_argument(&a.value) {
                        self.argument_setup.insert(stmt.range());
                    }
                    if matches!(a.value.as_ref(), Expr::Name(_)) {
                        self.forwarding.insert(stmt.range());
                    }
                }
            }
            Stmt::Return(ret) if matches!(ret.value.as_deref(), Some(Expr::Name(_))) => {
                self.forwarding.insert(stmt.range());
            }
            Stmt::If(node)
                if node.elif_else_clauses.is_empty()
                    && matches!(node.body.as_slice(), [Stmt::Raise(_)]) =>
            {
                self.guard_tests.insert(node.range(), node.test.range());
            }
            Stmt::While(_) => {
                self.loops.insert(stmt.range());
            }
            Stmt::For(node) => {
                self.loops.insert(stmt.range());
                if let (Some(first), Some(last)) = (node.body.first(), node.body.last()) {
                    self.loop_bodies
                        .insert(stmt.range(), first.range().cover(last.range()));
                }
            }
            Stmt::Expr(statement) => {
                if let Expr::Call(call) = statement.value.as_ref() {
                    self.discarded_calls.push(call);
                }
            }
            Stmt::With(_) => self.withs.push(stmt.range()),
            Stmt::Try(node) => {
                if let (Some(first), Some(last)) = (node.body.first(), node.body.last()) {
                    let handled = node.handlers.iter().flat_map(handled_names).collect();
                    self.guarded
                        .push((first.range().cover(last.range()), handled));
                }
            }
            Stmt::Raise(node) => {
                self.diagnostics.push(stmt.range());
                if let Some(name) = node.exc.as_deref().and_then(raised_name) {
                    self.raises.push((stmt.range(), name));
                }
            }
            Stmt::FunctionDef(node) => {
                self.nested_functions
                    .push((node.name.as_str(), node.range()));
                return self.visit_nested_function(node);
            }
            Stmt::ClassDef(node) => return self.visit_nested_class(node),
            _ => {}
        }
        visitor::walk_stmt(self, stmt);
    }
    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Call(call) => {
                let callee = match call.func.as_ref() {
                    Expr::Name(name) => Some(name.id.as_str()),
                    Expr::Attribute(method) => {
                        self.method_receivers.insert(method.value.range());
                        matches!(method.value.as_ref(), Expr::Name(n) if matches!(n.id.as_str(), "self" | "cls"))
                            .then(|| method.attr.as_str())
                    }
                    _ => None,
                };
                if callee.is_some() && callee == self.function_name {
                    self.recursive.push(call.range());
                }
            }
            Expr::Attribute(attr) => {
                self.receivers.insert(attr.value.range());
            }
            Expr::Subscript(index) => {
                self.receivers.insert(index.value.range());
            }
            _ => {}
        }
        match expr {
            Expr::Lambda(node) => self.visit_lambda(node),
            Expr::Name(name) => {
                if !name.ctx.is_load() {
                    self.bound.insert(name.id.as_str());
                    self.stores.push((name.id.as_str(), name.range()));
                }
                self.mentions
                    .entry(name.id.as_str())
                    .or_default()
                    .push(name.range());
            }
            _ => visitor::walk_expr(self, expr),
        }
    }
}

struct Candidate {
    range: TextRange,
    substantive: Option<TextRange>,
    op: Operation,
    value: f64,
    /// What a known shape is worth, or nothing.
    shape_value: usize,
    is_complete: bool,
    leaves_rename: bool,
    /// Which copies these lines belong to, if the function repeats them.
    copies: Option<usize>,
    /// The statement before these lines, if they are a long last step.
    follows: Option<TextRange>,
    facts: facts::Facts,
    size: usize,
}

/// A check or a log line hides no name and gives none to later steps.
fn makes_nothing(uses: &Uses) -> bool {
    uses.written.is_empty() && uses.changed.is_empty()
}

/// Several steps can prepare one effect, such as working out a path and then
/// touching the file if it exists. A reader who only wants to know that it
/// happened can skip all of it. Any slice of code has effects, so ask for more.
/// Every name written here stays here and at least two are handed on. One is
/// always in use between steps, so there is no place to cut the range in two.
/// The last step receives one and decides what to do. A final loop is left to
/// `dispatches`, because it is usually the main work of the function.
fn completes_effect(
    syntax: &Syntax,
    subject: &Subject,
    statements: &[&Statement],
    uses: &[Uses],
    split: &Split,
) -> bool {
    let flow = subject.flow;
    let is_private =
        |id: usize| !flow.parameters.contains(id) && syntax.confined(&flow.names[id], split.range);
    if !split.outputs.is_empty()
        || split.inputs.len() > 2
        || !uses.iter().flat_map(|u| u.written.iter()).all(is_private)
        || !statements
            .last()
            .is_some_and(|last| last.is_compound && !syntax.loops.contains(&last.range))
    {
        return false;
    }
    let mut made = uses[0].written.clone();
    let mut received = NameSet::default();
    let mut handed = NameSet::default();
    // Steps that receive nothing have to make something for a later one.
    let mut starts = vec![&uses[0].written];
    for (st, usage) in statements.iter().zip(uses).skip(1) {
        let in_use = made.and(&subject.needed[st.steps[0].start]);
        if in_use.is_empty() {
            return false;
        }
        received = in_use.and(&usage.touched);
        if received.is_empty() {
            starts.push(&usage.written);
        }
        handed.extend(&received);
        made.extend(&usage.written);
    }
    !received.is_empty()
        && handed.iter().count() >= 2
        && starts.iter().all(|names| !names.and(&handed).is_empty())
}

fn feeds_outputs(
    flow: &Dataflow,
    statements: &[Uses],
    outputs: &[String],
    hidden_count: usize,
) -> bool {
    // A producer must feed an output through local values. Merely reading
    // the same parameter as another producer cannot join the two.
    let mut dependencies = vec![NameSet::default(); flow.names.len()];
    let mut required = NameSet::default();
    let mut written = NameSet::default();
    if statements.last().is_none_or(makes_nothing) {
        return false;
    }
    for uses in statements {
        if makes_nothing(uses) {
            // Checking or logging a value made here belongs to the same work.
            // A step about anything else is a sign of a second operation.
            if uses.touched.and(&written).is_empty() {
                return false;
            }
            continue;
        }
        if !uses.changed.without(&written).is_empty() {
            return false;
        }
        let mut ancestors = uses.touched.and(&written);
        for i in ancestors.clone().iter() {
            ancestors.extend(&dependencies[i]);
        }
        ancestors.extend(&uses.written);
        for id in uses.written.iter().chain(uses.changed.iter()) {
            dependencies[id] = ancestors.clone();
            required.insert(id);
        }
        written.extend(&uses.written);
    }
    let ids: Vec<_> = outputs
        .iter()
        .map(|n| flow.names.iter().position(|s| s == n).unwrap())
        .collect();
    let mut covered = NameSet::default();
    for &id in &ids {
        covered.insert(id);
        covered.extend(&dependencies[id]);
    }
    if !required.without(&covered).is_empty() {
        return false;
    }
    if let [a, b] = ids[..] {
        let mut shared = dependencies[a].and(&dependencies[b]);
        shared.remove(a);
        shared.remove(b);
        let common = shared.iter().count();
        if common < 2 || common * 2 < hidden_count {
            return false;
        }
    }
    true
}

/// Check if the caller can return the result of a helper with these statements.
/// The dataflow already declines a path that carries on, such as another turn
/// of a loop or the end of a `finally` that then raises again. Reaching the
/// end of the function counts as a `return`. A range without a result does not
/// qualify, because it would leave a bare `return` in the caller.
fn finishes(syntax: &Syntax, split: &Split) -> bool {
    split.returns == Returns::Always
        && !split.awaits
        && split.unset.is_empty()
        && split.outputs.is_empty()
        && split.updated.is_empty()
        && syntax
            .results
            .0
            .iter()
            .any(|at| split.range.contains_range(*at))
}

/// A branch that computes and returns the answer is a complete operation. The
/// caller keeps the decision that leads there and passes one or two values.
/// The last statements of any other block are weak evidence, because every
/// start before the `return` looks equally good.
fn completes_branch(flow: &Dataflow, block: &Block, size: usize, split: &Split) -> bool {
    size >= 2
        && size == block.statements.len()
        && !std::ptr::eq(block, &flow.blocks[0])
        && split.inputs.len() <= 2
        && split.moved.len() >= 2
}

/// A single `if`, `for` or `try` can hold a whole search or calculation. Its
/// one result has to replace several names that only it uses.
fn computes_one_value(statements: &[&Statement], split: &Split, hidden: &[String]) -> bool {
    let [only] = statements else {
        return false;
    };
    only.is_compound
        && split.returns == Returns::Never
        && split.outputs.len() == 1
        && split.updated.is_empty()
        && split.inputs.len() <= 3
        && hidden.len() >= 3
}

/// A range that can move without changing what the function does.
struct Movable<'a> {
    split: &'a Split,
    statements: Vec<&'a Statement>,
    uses: Vec<Uses>,
    /// The caller returns what the helper returns.
    finishes: bool,
    start: usize,
    end: usize,
}

impl<'a> Movable<'a> {
    fn new(
        syntax: &Syntax,
        safety: &Safety,
        subject: &Subject,
        block: &'a Block,
        split: &'a Split,
        newlines: &[usize],
    ) -> Option<Self> {
        let range = split.range;
        if split.inputs.len() > 4 || split.outputs.len() > 2 {
            return None;
        }
        let statements: Vec<_> = block
            .statements
            .iter()
            .filter(|s| range.contains_range(s.range))
            .collect();
        let finishes = finishes(syntax, split);
        if !finishes && split.returns != Returns::Never {
            return None;
        }
        let uses: Vec<_> = statements
            .iter()
            .map(|st| Uses::new(subject.flow, st))
            .collect();
        if !safety.allows(split, subject, &statements, &uses) {
            return None;
        }
        // Text reports refer to whole lines. A semicolon or one-line suite
        // could cause the editor to move more than the analyzed statements.
        let source = subject.source;
        let before = source[..range.start().to_usize()].rsplit('\n').next()?;
        let after = source[range.end().to_usize()..]
            .split('\n')
            .next()?
            .trim_start();
        if !before.trim().is_empty() || !(after.is_empty() || after.starts_with('#')) {
            return None;
        }
        let line = |offset: TextSize| newlines.partition_point(|&pos| pos < offset.to_usize()) + 1;
        Some(Self {
            split,
            uses,
            statements,
            finishes,
            start: line(range.start()),
            end: line(range.end()),
        })
    }
}

/// A range that reads as one operation because of how it is written.
struct Shape {
    value: usize,
    forwarded: Vec<String>,
    guarded_input: Option<String>,
    checks: bool,
}

impl Shape {
    /// Recognize the few shapes that need no comparison with other ranges.
    fn new(syntax: &Syntax, subject: &Subject, block: &Block, movable: &Movable) -> Option<Self> {
        let Movable {
            split,
            statements,
            uses,
            finishes,
            ..
        } = movable;
        let flow = subject.flow;
        let range = split.range;
        let source = subject.source;
        let size = statements.len();
        let last = statements.last()?;
        let checks = split.code == Code::OnlyChecks;
        if *finishes && !completes_branch(flow, block, size, split) {
            return None;
        }
        // Moving a replaced name is safe, see `Run::misses_update`. It is only
        // worth a suggestion when the new value is the result of the whole range.
        if split.outputs.iter().any(|name| split.inputs.contains(name))
            && !syntax.rebinds_result(flow, statements, split)
        {
            return None;
        }
        let last_uses = uses.last()?;

        let effect = split.outputs.is_empty()
            && !finishes
            && syntax.loop_bodies.contains_key(&last.range)
            && size <= 2
            && (size == 1
                || (!uses[0].written.and(&last_uses.touched).is_empty()
                    && !statements[0].is_compound));
        // A debug assertion alone does not make a lookup a separate job.
        let validated = size == 2
            && last.is_compound
            && !split.inputs.is_empty()
            && last_uses.touched.without(&uses[0].touched).is_empty()
            && last_uses.raises
            && !last_uses.returns
            && last_uses.changed.is_empty()
            && last_uses.written.is_empty()
            && split.outputs.len() == 1
            && !uses[0].written.and(&last_uses.touched).is_empty();
        let completes =
            !effect && !finishes && completes_effect(syntax, subject, statements, uses, split);
        let hidden: Vec<_> = split
            .moved
            .iter()
            .filter(|name| {
                syntax.confined(name, range)
                    && !flow.parameters.iter().any(|id| flow.names[id] == **name)
            })
            .cloned()
            .collect();
        let complete = *finishes || computes_one_value(statements, split, &hidden);
        if (!effect && !complete && (size < 2 || split.inputs.len() > 3))
            || (checks && size < 3)
            || (!effect && !completes && !checks && !complete && split.outputs.is_empty())
        {
            return None;
        }
        if effect {
            if hidden.len() < 2 || !syntax.dispatches(last.range, split, &hidden) {
                return None;
            }
            for usage in uses {
                if !usage.changed.is_empty()
                    || !usage.deleted.is_empty()
                    || usage
                        .written
                        .iter()
                        .any(|id| split.inputs.contains(&flow.names[id]))
                {
                    return None;
                }
            }
        }
        let updates = uses.iter().filter(|u| !u.changed.is_empty()).count();
        let (forwarded, most_statements) =
            syntax.forwarded_parameters(flow, split, statements, uses);
        let (guards, guarded_input) = syntax
            .guarded_prefix(statements, &forwarded)
            .map_or((0, None), |(count, input)| (count, Some(input)));
        let mut quiet = 0;
        if !checks && !effect && !completes && !validated && !complete {
            // A few named calls that feed another call already read as a workflow.
            if statements.iter().all(|st| syntax.calls.contains(&st.range)) {
                return None;
            }
            if guards > 0
                && (split.outputs.len() != 1
                    || uses[..guards].iter().any(|guard| {
                        !guard.written.is_empty()
                            || !guard.changed.is_empty()
                            || !guard.deleted.is_empty()
                    }))
            {
                return None;
            }
            // A forwarded parameter can support one private local. Two setup
            // statements or a partial update are weak evidence on their own.
            let handles_parameter = most_statements >= 3 && last_uses.changed.is_empty();
            let enough_locals =
                hidden.len() >= 2 || (hidden.len() == 1 && (updates >= 2 || handles_parameter));
            if guards == 0 && !enough_locals {
                return None;
            }
            if !feeds_outputs(flow, &uses[guards..], &split.outputs, hidden.len()) {
                return None;
            }
            quiet = uses[guards..].iter().filter(|u| makes_nothing(u)).count();
        }

        let paragraph = usize::from(starts_paragraph(source, range.start()))
            + usize::from(ends_paragraph(source, range.end()));
        let value = if validated {
            5
        } else if checks {
            6
        } else {
            // Another branch can reuse a name. Its value still ends with this one.
            let private = if *finishes {
                split.moved.len()
            } else {
                hidden.len()
            };
            4 * private.min(10)
                + 5 * usize::from(guards > 0)
                + 5 * usize::from(syntax.chooses_output(last, split))
                + paragraph * 3
                + usize::from(
                    updates >= 2
                        && last_uses.changed.is_empty()
                        && !last.is_compound
                        && !uses[size - 2].changed.is_empty(),
                ) * 5
        } + 2 * forwarded.len().min(2);
        let price = split.inputs.len()
            + 4 * split.outputs.len().saturating_sub(1)
            + 4 * quiet
            + usize::from(!last_uses.changed.is_empty() && !effect && !last.is_compound) * 6;
        // A result explains more to the caller than an effect does. Suggest an
        // effect only where nothing else claims the same lines.
        let value = if completes {
            1
        } else {
            value.saturating_sub(price)
        };
        if value == 0 {
            return None;
        }
        Some(Self {
            value,
            forwarded,
            guarded_input,
            checks,
        })
    }
}

fn candidate(
    syntax: &Syntax,
    safety: &Safety,
    subject: &Subject,
    place: &Place,
    split: &Split,
    newlines: &[usize],
) -> Option<Candidate> {
    let flow = subject.flow;
    let movable = Movable::new(syntax, safety, subject, place.block, split, newlines)?;
    let shape = Shape::new(syntax, subject, place.block, &movable);
    let proposal = Proposal::new(syntax, subject, place, &movable)?;
    if shape.is_none() && !proposal.is_complete {
        return None;
    }
    let Movable {
        statements,
        uses,
        finishes,
        start,
        end,
        ..
    } = movable;
    let changed = split.inputs.iter().filter(|name| {
        let has = |names: &NameSet| names.iter().any(|id| flow.names[id] == **name);
        uses.iter().any(|u| has(&u.changed)) && !uses.iter().any(|u| has(&u.written))
    });
    let is_last_step = finishes && end - start + 1 >= facts::LAST_STEP;
    let before = place.block.statements.iter().map(|st| st.range);
    let follows = before
        .take_while(|range| range.end() <= split.range.start())
        .last()
        .filter(|_| is_last_step);
    let op = Operation {
        code: split.code,
        start,
        end,
        changed: changed.cloned().collect(),
        inputs: split.inputs.clone(),
        outputs: split.outputs.clone(),
        hidden: proposal.private,
        forwarded: shape
            .as_ref()
            .map_or(vec![], |shape| shape.forwarded.clone()),
        guarded_input: shape.as_ref().and_then(|shape| shape.guarded_input.clone()),
        returns_branch: finishes,
        checks: shape.as_ref().is_some_and(|shape| shape.checks),
        ..Operation::default()
    };
    Some(Candidate {
        range: split.range,
        substantive: syntax.substantive_span(statements.iter().map(|st| st.range)),
        op,
        size: statements.len(),
        value: 0.0,
        shape_value: shape.as_ref().map_or(0, |shape| shape.value),
        is_complete: proposal.is_complete,
        leaves_rename: proposal.leaves_rename,
        copies: None,
        follows,
        facts: proposal.facts,
    })
}

/// Fewer lines than this around or inside a `with` stay in the caller.
const SHORT_WITH: usize = 6;

/// Check if a function does all its work in one branch and otherwise returns.
/// Moving that branch leaves a caller with nothing but the condition.
fn is_whole_function(flow: &Dataflow, block: &Block, split: &Split) -> bool {
    let [branch, _] = flow.blocks[0].statements.as_slice() else {
        return false;
    };
    let (Some(first), Some(last)) = (block.statements.first(), block.statements.last()) else {
        return false;
    };
    split.returns == Returns::Always
        && branch.range.contains_range(split.range)
        && split.range == first.range.cover(last.range)
        && enclosing_blocks(flow, block) == 1
}

/// Count the lines from the first statement of a function to its last.
pub(super) fn count_lines(source: &str, flow: &Dataflow) -> usize {
    let body = flow.blocks.first().map_or(&[][..], |b| &b.statements);
    let (Some(first), Some(last)) = (body.first(), body.last()) else {
        return 0;
    };
    source[first.range.cover(last.range).to_std_range()]
        .matches('\n')
        .count()
        + 1
}

/// Count the statements that hold this block, such as a loop in an `if`.
fn enclosing_blocks(flow: &Dataflow, block: &Block) -> usize {
    let Some(first) = block.statements.first() else {
        return 0;
    };
    flow.blocks
        .iter()
        .flat_map(|other| &other.statements)
        .filter(|st| st.range != first.range && st.range.contains_range(first.range))
        .count()
}

/// The functions around the current one, with the variables of each.
#[derive(Default)]
pub(super) struct Scopes(Vec<(TextRange, HashSet<String>)>);

impl Scopes {
    /// Go to the next function in the file. Get the variables that it borrows
    /// from the functions around it, which a helper cannot see.
    pub(super) fn enter(&mut self, function: &StmtFunctionDef, flow: &Dataflow) -> HashSet<String> {
        self.0
            .retain(|(range, _)| range.contains_range(function.range()));
        let enclosing = self.0.iter().flat_map(|(_, names)| names.clone()).collect();
        self.0.push((function.range(), own_names(flow)));
        enclosing
    }
}

/// List the ranges of one function that could be suggested, by their last line.
fn list_candidates(
    source: &str,
    tokens: &Tokens,
    newlines: &[usize],
    node: &StmtFunctionDef,
    flow: &Dataflow,
    enclosing: &HashSet<String>,
) -> Vec<Candidate> {
    let mut syntax = Syntax {
        function_name: Some(node.name.as_str()),
        ..Syntax::default()
    };
    syntax.visit_body(&node.body);
    syntax.results.visit_body(&node.body);
    let Some(body) = flow.blocks.first() else {
        return vec![];
    };
    let Some(substantive) = syntax.substantive_span(body.statements.iter().map(|st| st.range))
    else {
        return vec![];
    };
    let mut kinds = Kinds::default();
    kinds.visit_body(&node.body);
    let total_lines = count_lines(source, flow);
    let mut subject = Subject::new(source, flow, &[]);
    subject.planning = true;
    let Some(safety) = Safety::new(node, &subject, enclosing) else {
        return vec![];
    };
    let mut pool = Vec::new();
    for block in flow.blocks.iter().filter(|b| b.statements.len() <= 120) {
        let place = Place {
            kinds: &kinds,
            block,
            depth: enclosing_blocks(flow, block),
            total_lines,
        };
        for split in subject.find_candidates(block) {
            if !split.range.contains_range(substantive)
                && !syntax.explains_caller(&subject, place.block, &split)
            {
                pool.extend(candidate(
                    &syntax, &safety, &subject, &place, &split, newlines,
                ));
            }
        }
    }
    syntax.keep_defaults(flow, &mut pool);
    Words::new(source, tokens.in_range(node.range()), flow).mark_copies(&mut pool);
    facts::score(&mut pool, kinds.is_layered);
    pool.sort_by_key(|c| c.range.end());
    pool
}

/// List the ranges of one function that earn a place by their evidence.
pub(super) fn choices(
    source: &str,
    tokens: &Tokens,
    newlines: &[usize],
    node: &StmtFunctionDef,
    flow: &Dataflow,
    enclosing: &HashSet<String>,
) -> Vec<Choice> {
    let pool = list_candidates(source, tokens, newlines, node, flow, enclosing);
    // A last step can still become worth it beside another helper.
    let could_join =
        |c: &Candidate| c.is_complete && c.follows.is_some() && c.value + last_step_credit() > 0.0;
    pool.into_iter()
        .filter(|c| c.value > 0.0 || could_join(c))
        .map(|c| Choice {
            range: c.range,
            substantive: c.substantive,
            op: c.op,
            value: c.value,
            size: c.size,
            follows: c.follows,
        })
        .collect()
}
