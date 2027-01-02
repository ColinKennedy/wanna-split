//! Rank contiguous groups of statements by what a helper can own.
mod branch_bodies;
mod branch_operations;
mod callable;
mod caller;
mod closure;
mod collection;
mod comprehensions;
mod configuration;
mod conversion;
mod dispatch;
mod early_results;
mod emission;
pub mod evidence;
mod fields;
mod ignores;
mod local_functions;
mod mapping_sections;
mod mutation;
mod passes;
mod payload;
mod postconditions;
mod preview;
mod printing;
mod products;
mod projection;
mod related;
mod reordering;
mod repeated;
mod resolution;
mod reuse;
mod rules;
mod scans;
mod scope;
mod sections;
mod shared_target;
mod strategies;
mod terminal;
mod traversal;
mod validated_record;
mod writeback;

use super::*;
use crate::{dataflow, functions::find_functions};
use clap::ValueEnum;
pub use early_results::EarlyResult;
pub use preview::SourcePreview;
pub use reordering::{Lines, Reorder, Safety, Side};
use ruff_python_ast::{
    token::Tokens,
    visitor::{self, Visitor},
    BoolOp, Expr, ExprCall, ModModule, Stmt, StmtFunctionDef,
};
use ruff_python_parser::{parse_module, Parsed};
use ruff_text_size::Ranged;
use serde::Serialize;
use std::collections::{HashMap, HashSet};
use std::fmt::Write;

#[derive(Default)]
struct Syntax<'a> {
    sensitive: bool,
    // Only a whole branch can delegate its yields. The ordinary planner and
    // enclosing helpers must still reject every generator.
    yields: HashSet<TextSize>,
    waits: bool,
    nested_scope: bool,
    function_name: Option<&'a str>,
    recursive: Vec<TextRange>,
    shadows_measurement: bool,
    repeated: repeated::Calls<'a>,
    lists: sections::Lists<'a>,
    mapping_sections: mapping_sections::Sections<'a>,
    stores: projection::Stores<'a>,
    branches: emission::Branches<'a>,
    operations: branch_operations::Sites<'a>,
    // Include references in enclosing conditions, even outside candidate blocks.
    mentions: HashMap<&'a str, Vec<TextRange>>,
    // Only plain assignments to one local can replace an incoming binding.
    assignments: HashMap<TextRange, &'a str>,
    choices: HashMap<TextRange, &'a str>,
    // An alias may start a resolution inside a branch. Only statements in
    // that same suite can belong to it.
    aliases: HashMap<TextSize, &'a [Stmt]>,
    literal_defaults: HashMap<TextRange, &'a str>,
    guard_tests: HashMap<TextRange, TextRange>,
    plain_misses: HashSet<TextRange>,
    diagnostics: Vec<TextRange>,
    receivers: HashSet<TextRange>,
    method_receivers: HashSet<TextRange>,
    // A store in a comprehension shadows a parameter without changing the
    // function's binding. Don't credit repeated uses of that spelling.
    bound: HashSet<&'a str>,
    calls: HashSet<TextRange>,
    loop_bodies: HashMap<TextRange, TextRange>,
    after_scan: HashMap<TextSize, &'a [Stmt]>,
    /// Calls such as `warn(..., stacklevel=2)`, which a helper would mislead.
    counts_callers: Vec<TextRange>,
    discarded_calls: Vec<&'a ExprCall>,
    argument_setup: HashSet<TextRange>,
    forwarding: HashSet<TextRange>,
}

// Reading an argument or choosing an empty collection for it can surround
// a useful call. On its own it rarely gives a second helper a separate job.
fn prepares_argument(value: &Expr) -> bool {
    match value {
        Expr::Name(_) => true,
        Expr::Attribute(attr) => matches!(attr.value.as_ref(), Expr::Name(_)),
        Expr::BoolOp(op) if op.op == BoolOp::Or => {
            let [input, default] = op.values.as_slice() else {
                return false;
            };
            prepares_argument(input)
                && match default {
                    Expr::List(list) => list.elts.is_empty(),
                    Expr::Tuple(tuple) => tuple.elts.is_empty(),
                    Expr::Dict(dict) => dict.items.is_empty(),
                    _ => false,
                }
        }
        _ => false,
    }
}

fn assignment(stmt: &Stmt) -> Option<(&str, &Expr)> {
    let (target, value) = match stmt {
        Stmt::Assign(a) if a.targets.len() == 1 => (&a.targets[0], a.value.as_ref()),
        Stmt::AnnAssign(a) => (a.target.as_ref(), a.value.as_deref()?),
        _ => return None,
    };
    Some((target.as_name_expr()?.id.as_str(), value))
}

/// Require a complete sequence here, not a subsequence of an inner suite.
fn siblings<'a>(body: &'a [Stmt], split: &Split) -> Option<&'a [Stmt]> {
    related::top_level(body, split).map(|(run, _)| run)
}

/// A comprehension variable with the same spelling is not evidence.
fn inputs(value: &Expr) -> impl Iterator<Item = &str> {
    let mut syntax = Syntax::default();
    syntax.visit_expr(value);
    syntax
        .mentions
        .into_keys()
        .filter(move |&n| !syntax.bound.contains(n))
}

impl Syntax<'_> {
    /// A leading literal default for the result can travel with the
    /// branches that replace it. Leaving it behind creates an unused
    /// assignment immediately before the new call.
    fn replaced_default(
        &self,
        subject: &Subject,
        split: &Split,
        statements: &[&Statement],
    ) -> bool {
        let ([result], [first, second, ..]) = (split.outputs.as_slice(), statements) else {
            return false;
        };
        self.literal_defaults.get(&first.range).copied() == Some(result.as_str())
            && !subject.needed[second.steps[0].start]
                .iter()
                .any(|id| subject.flow.names[id] == *result)
    }

    fn confined(&self, name: &str, range: TextRange) -> bool {
        self.mentions
            .get(name)
            .is_some_and(|mentions| mentions.iter().all(|at| range.contains_range(*at)))
    }

    fn hidden(&self, flow: &Dataflow, split: &Split) -> Vec<String> {
        split
            .moved
            .iter()
            .filter(|name| {
                self.confined(name, split.range)
                    && !flow.parameters.iter().any(|id| flow.names[id] == **name)
            })
            .cloned()
            .collect()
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
        uncredited: Option<usize>,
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
                .enumerate()
                .filter(|(i, st)| {
                    Some(*i) != uncredited && reads.clone().any(|at| st.range.contains_range(*at))
                })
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

impl<'a> Visitor<'a> for Syntax<'a> {
    fn visit_body(&mut self, body: &'a [Stmt]) {
        self.operations.record(body);
        for pair in body.windows(2) {
            if resolution::plain_miss(&pair[0], &pair[1]) {
                self.plain_misses
                    .insert(pair[0].range().cover(pair[1].range()));
            }
        }
        for (index, stmt) in body.iter().enumerate() {
            if matches!(&body[index..], [Stmt::For(_), Stmt::If(_), ..]) {
                self.after_scan.insert(stmt.end(), &body[index + 1..]);
            }
            if matches!(assignment(stmt), Some((_, Expr::Name(_)))) {
                self.aliases.insert(stmt.start(), &body[index..]);
            }
            self.visit_stmt(stmt);
        }
    }

    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if let Stmt::If(choice) = stmt {
            if let Some(name) = related::chosen_name(choice) {
                self.choices.insert(stmt.range(), name);
            }
            self.branches.record(&choice.body);
            for alternate in &choice.elif_else_clauses {
                self.branches.record(&alternate.body);
            }
        }
        if !self.shadows_measurement {
            self.repeated.record(stmt);
        }
        self.lists.record(stmt);
        match stmt {
            Stmt::Assign(a) => {
                if matches!(a.value.as_ref(), Expr::Call(_)) {
                    self.calls.insert(stmt.range());
                }
                if let [Expr::Name(target)] = a.targets.as_slice() {
                    self.assignments.insert(stmt.range(), target.id.as_str());
                    if a.value.is_literal_expr() {
                        self.literal_defaults
                            .insert(stmt.range(), target.id.as_str());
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
            Stmt::Raise(_) => self.diagnostics.push(stmt.range()),
            Stmt::For(node) => {
                self.stores.record(node);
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
            // The outer planner does not own the nested function's locals.
            // ScopeBarriers handles the definition and its references.
            Stmt::FunctionDef(_) => return,
            Stmt::ClassDef(_) | Stmt::Nonlocal(_) => self.sensitive = true,
            _ => {}
        }
        if !self.sensitive {
            visitor::walk_stmt(self, stmt);
        }
    }
    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Generator(generator) = expr {
            if self.nested_scope {
                if let Some(iterable) = scope::independent_iterable(generator) {
                    self.visit_expr(iterable);
                    return;
                }
            }
        }
        match expr {
            Expr::Call(call)
                if call.arguments.is_empty()
                    && matches!(call.func.as_ref(), Expr::Name(n) if n.id == "dir") =>
            {
                self.sensitive = true;
                return;
            }
            Expr::Call(call) => {
                if safety::counts_callers(call) {
                    self.counts_callers.push(call.range());
                }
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
            Expr::Lambda(callback) => {
                // Defaults run here. ScopeBarriers keeps the callback itself and
                // its late-bound names in place without counting its parameters
                // as uses of similarly named locals in the caller.
                if let Some(parameters) = &callback.parameters {
                    self.visit_parameters(parameters);
                }
            }
            Expr::Yield(_) | Expr::YieldFrom(_) if !self.nested_scope => {
                self.yields.insert(expr.start());
                visitor::walk_expr(self, expr);
            }
            Expr::Yield(_) | Expr::YieldFrom(_) => self.sensitive = true,
            // Only the candidates for generators get past this. They refuse
            // a range that waits.
            Expr::Await(_) => {
                self.waits = true;
                visitor::walk_expr(self, expr);
            }
            Expr::Name(name)
                if matches!(
                    name.id.as_str(),
                    "locals" | "vars" | "eval" | "exec" | "super"
                ) =>
            {
                self.sensitive = true
            }
            Expr::Name(name) => {
                if !name.ctx.is_load() {
                    self.bound.insert(name.id.as_str());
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

#[derive(Clone, Copy, Debug, ValueEnum, PartialEq, Eq)]
pub enum Style {
    Ranges,
    Caller,
    Deep,
    Review,
    Outline,
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct OwnedClosure {
    pub name: String,
    pub captures: Vec<String>,
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct CallerAssignment {
    pub target: String,
    pub value: String,
}

#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize)]
pub struct Operation {
    pub code: Code,
    pub start: usize,
    pub end: usize,
    pub inputs: Vec<String>,
    pub outputs: Vec<String>,
    /// Pass these objects directly. Their mutations are visible to the caller.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub mutates: Vec<String>,
    /// The initial call replaces a binding. Edits apply to its return value.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub edits_replacement: bool,
    /// The final RHS belongs to the helper. The store stays in the caller.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub assignment: Option<CallerAssignment>,
    /// Evaluate this append receiver in the caller after constructing the record.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub caller_append: Option<String>,
    /// Delegate to a generator in the original branch without collecting it.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub yield_from: bool,
    /// Return the branch result directly, including None on fallthrough.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub returns_or_none: bool,
    /// Preserve every bare exit using a success flag, even if a successful
    /// result could itself be None.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub success_flag: Option<String>,
    /// Some paths return from the caller, and the others carry on after the call.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub early_result: Option<EarlyResult>,
    /// Every path returns from the caller. Preserve any exception fallback.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub returns_branch: bool,
    /// A handled lookup failure leaves the caller's initial None intact.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub fallback_none: bool,
    /// The helper preserves the branch's final return expression.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub returns: Option<String>,
    /// Both outcomes of a final conversion return from the caller.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub converts: Option<String>,
    /// This local definition and all calls to it belong to the helper.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub owned_closure: Option<OwnedClosure>,
    /// Choose between an existing callable and an adapter with stable captures.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub callback: Option<OwnedClosure>,
    /// The functions that a range defines, if it also has the code that needs them.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub local_functions: Vec<String>,
    /// Ranges with the same first line refer to a single shared helper.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub reuse: Option<usize>,
    /// The caller returns this branch's result. Success fills this input.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub fills: Option<String>,
    /// A provisional value starts here, then survives fallback and validation.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub resolved_from: Option<String>,
    pub hidden: Vec<String>,
    /// Parameters whose repeated uses all belong to this operation.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub forwarded: Vec<String>,
    /// The parameter tested by each leading guard and used by the computation.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub guarded_input: Option<String>,
    /// A caller-owned list that this operation extends in place, in order.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub appends_to: Option<String>,
    /// Keep both the unused assignment and each subsequent evaluation.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub repeated_call: Option<String>,
    /// Evaluate both scans fully before the caller chooses a branch.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub complete_scans: bool,
    /// A complete choice between the empty message and formatted rows.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub print_section: bool,
    pub checks: bool,
    /// Inputs that the operation may change in place. No rule has checked
    /// them, unlike `mutates`.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub changed: Vec<String>,
    /// One statement inside these lines that stays in the caller. It has to
    /// move out of the way first.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub reorder: Option<Reorder>,
    pub children: Vec<Operation>,
}

#[derive(Serialize, Debug)]
pub struct Finding {
    pub function: String,
    pub plans: Vec<Vec<Operation>>,
}

struct Candidate {
    range: TextRange,
    substantive: Option<TextRange>,
    op: Operation,
    value: usize,
    size: usize,
    /// A rule knows what these lines do. Otherwise they only look like one
    /// operation, and the evidence has to decide.
    is_known: bool,
}

/// A range that competes for a place in a plan.
struct Choice {
    range: TextRange,
    substantive: Option<TextRange>,
    op: Operation,
    value: f64,
    size: usize,
    /// The statement before these lines, if they are a long last step.
    follows: Option<TextRange>,
}

/// More than any evidence is worth, so a known operation always goes first.
const KNOWN: f64 = 1000.0;

impl From<Candidate> for Choice {
    fn from(c: Candidate) -> Self {
        Self {
            range: c.range,
            substantive: c.substantive,
            op: c.op,
            value: if c.is_known {
                KNOWN + evidence::facts::number(c.value)
            } else {
                evidence::facts::SHAPE_LEAST * evidence::facts::number(c.value)
            },
            size: c.size,
            follows: None,
        }
    }
}

fn feeds_outputs(
    subject: &Subject,
    statements: &[&Statement],
    usages: &[Uses],
    outputs: &[String],
    hidden_count: usize,
    uncredited: Option<usize>,
    series: Option<&str>,
) -> bool {
    // A producer must feed an output through local values. Merely reading
    // the same parameter as another producer cannot join the two.
    let flow = subject.flow;
    // Track which assignment produced the value, not just the spelling of
    // its target. Two independent loops can reuse every scratch name.
    let mut producers = Vec::new();
    let mut dependencies = vec![NameSet::default(); flow.names.len()];
    let mut written = NameSet::default();
    for (i, (stmt, uses)) in statements.iter().zip(usages).enumerate() {
        if Some(i) == uncredited {
            continue;
        }
        if uses.written.is_empty() && uses.changed.is_empty() {
            return false;
        }
        if !uses.changed.without(&written).is_empty() {
            return false;
        }
        let mut ancestors = NameSet::default();
        let incoming = &subject.needed[stmt.steps[0].start];
        for id in uses.touched.and(incoming).iter() {
            ancestors.extend(&dependencies[id]);
        }
        for id in uses.written.iter() {
            ancestors.insert(producers.len());
            producers.push(id);
        }
        for id in uses.written.iter().chain(uses.changed.iter()) {
            dependencies[id] = ancestors.clone();
        }
        written.extend(&uses.written);
    }
    let ids: Vec<_> = outputs
        .iter()
        .map(|n| flow.names.iter().position(|s| s == n).unwrap())
        .collect();
    let mut covered = NameSet::default();
    for &id in &ids {
        covered.extend(&dependencies[id]);
    }
    if covered.iter().count() != producers.len() {
        return false;
    }
    if let [a, b] = ids[..] {
        let mut shared: NameSet = dependencies[a]
            .and(&dependencies[b])
            .iter()
            .map(|index| producers[index])
            .collect();
        shared.remove(a);
        shared.remove(b);
        let common = shared.iter().count();
        if common < 2 || common * 2 < hidden_count {
            return shared
                .iter()
                .any(|id| series == Some(flow.names[id].as_str()));
        }
    }
    true
}

/// Reports identify whole lines. A semicolon or one-line suite could
/// cause an editor to move more than the analyzed statements.
fn whole_lines(source: &str, range: TextRange, newlines: &[usize]) -> Option<(usize, usize)> {
    let before = source[..range.start().to_usize()].rsplit('\n').next()?;
    let after = source[range.end().to_usize()..]
        .split('\n')
        .next()?
        .trim_start();
    if !before.trim().is_empty() || !(after.is_empty() || after.starts_with('#')) {
        return None;
    }
    let line = |offset: TextSize| newlines.partition_point(|&pos| pos < offset.to_usize()) + 1;
    Some((line(range.start()), line(range.end())))
}

/// Ask the control-flow analysis only about this terminal suffix.
fn terminal_split(subject: &Subject, body: &[Stmt]) -> Option<Split> {
    let last = body.last()?.range();
    let block = subject.flow.blocks.iter().find(|b| {
        b.statements.len() <= 120 && b.statements.last().is_some_and(|s| s.range == last)
    })?;
    let statements = &block.statements[block.statements.len().checked_sub(body.len())?..];
    sibling_split(subject, statements, body.first()?.range().cover(last))
}

fn sibling_split(subject: &Subject, statements: &[Statement], range: TextRange) -> Option<Split> {
    let uses: Vec<_> = statements
        .iter()
        .map(|st| Uses::new(subject.flow, st))
        .collect();
    subject
        .find_candidates_from(statements, &uses)
        .into_iter()
        .find(|s| s.range == range)
}

fn candidate(
    body: &[Stmt],
    syntax: &Syntax,
    barriers: &scope::ScopeBarriers,
    subject: &Subject,
    block: &Block,
    mut split: Split,
    newlines: &[usize],
) -> Option<Candidate> {
    let flow = subject.flow;
    let range = split.range;
    if !split.unset.is_empty()
        || split.awaits
        || split.inputs.len() > 5
        || split.outputs.len() > 5
        // Keep the recursive step visible with its stopping conditions.
        || syntax.recursive.iter().any(|call| range.contains_range(*call))
    {
        return None;
    }
    let mut hidden = syntax.hidden(flow, &split);
    if dispatch::ordered(body, &split, &hidden) {
        if barriers.excludes(&split) {
            return None;
        }
        let (start, end) = whole_lines(subject.source, range, newlines)?;
        return Some(Candidate {
            range,
            is_known: true,
            substantive: Some(range),
            size: siblings(body, &split)?.len(),
            value: 4 * hidden.len() - split.inputs.len(),
            op: Operation {
                start,
                end,
                inputs: split.inputs,
                hidden,
                ..Operation::default()
            },
        });
    }
    if split.inputs.len() > 4 {
        return None;
    }
    if let Some(operation) =
        branch_operations::candidate(body, syntax, barriers, subject, &split, &hidden, newlines)
    {
        return Some(operation);
    }
    if hidden == split.moved && comprehensions::staged(body, &split) {
        if barriers.excludes(&split) {
            return None;
        }
        let (start, end) = whole_lines(subject.source, range, newlines)?;
        return Some(Candidate {
            range,
            is_known: true,
            substantive: Some(range),
            size: siblings(body, &split)?.len(),
            value: 4,
            op: Operation {
                start,
                end,
                inputs: split.inputs,
                outputs: split.outputs,
                hidden,
                returns_branch: split.returns == Returns::Always,
                ..Operation::default()
            },
        });
    }
    let (returns, converts) = match split.returns {
        Returns::Never => (None, None),
        Returns::Always if conversion::result(body, &split) => {
            (None, Some(split.inputs[0].clone()))
        }
        Returns::Always => (
            Some(
                terminal::builder(body, syntax, &mut split)
                    .or_else(|| terminal::optional_map(body, syntax, &split))
                    .or_else(|| collection::builder(body, syntax, &split, barriers))?,
            ),
            None,
        ),
        Returns::WithSignal if subject.guarded_result == Some(range) => {
            let [output] = split.outputs.as_slice() else {
                return None;
            };
            let run = siblings(body, &split)?;
            if assignment(run.last()?)?.0 != output
                || split.inputs.len() != 1
                || !split.updated.is_empty()
                || split.moved.len() < 4
                || split.raises
                || hidden != split.moved
                || barriers.excludes(&split)
            {
                return None;
            }
            let (start, end) = whole_lines(subject.source, range, newlines)?;
            return Some(Candidate {
                range,
                is_known: true,
                substantive: Some(range),
                size: run.len(),
                value: 4 * split.moved.len() - 5,
                op: Operation {
                    start,
                    end,
                    inputs: split.inputs,
                    outputs: split.outputs,
                    hidden: split.moved,
                    success_flag: Some(barriers.find_unused("ok", syntax, flow)),
                    ..Operation::default()
                },
            });
        }
        Returns::IfNotNone | Returns::WithSignal => {
            return early_results::candidate(
                body, syntax, barriers, subject, &split, &hidden, newlines,
            )
        }
    };
    let checks = split.code == Code::OnlyChecks;
    let statements: Vec<_> = block
        .statements
        .iter()
        .filter(|s| range.contains_range(s.range))
        .collect();
    let size = statements.len();
    let source = subject.source;
    let last = statements.last()?;
    let uses: Vec<_> = statements.iter().map(|st| Uses::new(flow, st)).collect();
    let last_uses = uses.last()?;
    let record = if split.outputs.len() > 3 {
        Some(related::normalized_fields(body, &split, &hidden)?)
    } else {
        None
    };
    let builds = size == 2
        && (payload::builds(body, &split, &hidden)
            || comprehensions::filtered_entries(body, &split, &hidden, barriers));
    if let Some(mutates) = mutation::stream::consumers(body, &split, &hidden) {
        if barriers.excludes_except(&split, scope::Ownership::Stream) {
            return None;
        }
        let (start, end) = whole_lines(source, range, newlines)?;
        return Some(Candidate {
            range,
            is_known: true,
            substantive: Some(range),
            size,
            value: 4 * hidden.len() - split.inputs.len(),
            op: Operation {
                start,
                end,
                inputs: split.inputs,
                mutates,
                hidden,
                ..Operation::default()
            },
        });
    }
    let owned_closure = closure::owned(body, syntax, flow, &split);
    let selected = callable::configuration(body, &split, &hidden, barriers);
    let mutation = mutation::target(body, &split, &hidden, flow, &uses)
        .or_else(|| syntax.mapping_sections.target(&split, &hidden, flow, &uses))
        .or_else(|| selected.map(str::to_owned));
    let callback = closure::adapter(body, flow, &split);
    let (start, end) = whole_lines(source, range, newlines)?;
    let (first_line, last_line) = whole_lines(source, local_functions::cover(body)?, newlines)?;
    let lines = end + 1 - start;
    // Moving nearly the whole function only gives it a second name.
    let is_section = lines >= 8 && 4 * lines <= 3 * (last_line + 1 - first_line);
    if is_section && owned_closure.is_none() && callback.is_none() {
        if let Some(local_functions) = local_functions::owned(body, flow, &split) {
            if barriers.excludes_except(&split, scope::Ownership::LocalFunctions) {
                return None;
            }
            return Some(Candidate {
                range,
                is_known: true,
                substantive: Some(range),
                size,
                value: 4 * hidden.len() + 5 - split.inputs.len(),
                op: Operation {
                    start,
                    end,
                    inputs: split.inputs,
                    outputs: split.outputs,
                    hidden,
                    local_functions,
                    ..Operation::default()
                },
            });
        }
    }
    if is_section && mutation.is_none() {
        let target = shared_target::find(body, &split, &hidden);
        let is_free = !barriers.excludes_except(&split, scope::Ownership::SharedTarget);
        if let Some(target) = target.filter(|_| is_free) {
            return Some(Candidate {
                range,
                // A range that reaches further and has its own evidence is better.
                is_known: false,
                substantive: Some(range),
                size,
                value: 4 * hidden.len() - split.inputs.len(),
                op: Operation {
                    start,
                    end,
                    inputs: split.inputs,
                    mutates: vec![target],
                    hidden,
                    ..Operation::default()
                },
            });
        }
    }
    let product = if size == 2 && split.raises && split.outputs.is_empty() {
        validated_record::operation(body, &split, &hidden, syntax, source)
    } else {
        products::operation(body, &split, &hidden)
    };
    let ownership = if product.as_ref().is_some_and(|op| !op.mutates.is_empty()) {
        scope::Ownership::Partition
    } else if callback.is_some() {
        scope::Ownership::Adapter
    } else if selected.is_some() {
        scope::Ownership::SelectedCallable
    } else if mutation.is_some() {
        scope::Ownership::Mutation
    } else if owned_closure.is_some() {
        scope::Ownership::Closure
    } else if builds {
        scope::Ownership::Record
    } else {
        scope::Ownership::Ordinary
    };
    if barriers.excludes_except(&split, ownership) {
        return None;
    }
    if let Some(op) = product {
        let (start, end) = whole_lines(source, range, newlines)?;
        return Some(Candidate {
            range,
            is_known: true,
            substantive: Some(range),
            size,
            value: 4 * op.hidden.len() - op.inputs.len(),
            op: Operation { start, end, ..op },
        });
    }
    let setup = size == 1 && configuration::setup(body, &split);
    let scoped_effect = !checks
        && split.returns == Returns::Never
        && split.outputs.is_empty()
        && split.inputs.len() <= 3
        && (setup
            || mutation.is_some()
            || owned_closure.is_some()
            || fields::cohesive(body, &split, &hidden)
            || dispatch::populates(body, &split, &hidden)
            || writeback::publishes(body, &split, &hidden));
    let cursor = related::flushed_cursor(body, &split, &hidden);
    let writer = (split.returns == Returns::Never && !checks && !scoped_effect)
        .then(|| syntax.branches.writer(&split))
        .flatten();
    let edits_replacement = fields::edits_replacement(body, &split, &hidden);
    let appends_to = if !scoped_effect
        && writer.is_none()
        && cursor.is_none()
        && !split.updated.is_empty()
        && !edits_replacement
        && !syntax.rebinds_result(flow, &statements, &split)
    {
        Some(sections::appends_to(
            body,
            barriers,
            syntax,
            flow,
            &split,
            &statements,
            &uses,
        )?)
    } else {
        None
    };
    let section = appends_to.is_some();
    let traversal = split.outputs.len() == 3;
    let effect = !checks
        && !scoped_effect
        && !section
        && split.outputs.is_empty()
        && syntax.loop_bodies.contains_key(&last.range)
        && size <= 2
        && (size == 1
            || (!uses[0].written.and(&last_uses.touched).is_empty() && !statements[0].is_compound));
    let validated = resolution::selection(body, &split)
        || (size == 2 && split.raises && scans::lookup(body, &split, &hidden))
        || (size == 2
        && !split.inputs.is_empty()
        // A debug assertion alone does not make a lookup a separate job.
        && last.is_compound
        && last_uses.touched.without(&uses[0].touched).is_empty()
        && last_uses.raises
        && !last_uses.returns
        && last_uses.changed.is_empty()
        && last_uses.written.is_empty()
        && split.outputs.len() == 1
        && !uses[0].written.and(&last_uses.touched).is_empty());
    let ordinary = !scoped_effect
        && writer.is_none()
        && !effect
        && !section
        && split.returns == Returns::Never;
    let projection = syntax
        .stores
        .finish(syntax, barriers, flow, source, &split)
        .or_else(|| projection::field_total(body, syntax, barriers, source, &split));
    let comparison = checks && size == 1 && scans::duplicate_check(body, &split, &hidden);
    let selection = ordinary
        && size == 2
        && !hidden.is_empty()
        && collection::nested_selection(body, syntax, &split, barriers);
    if (ordinary
        && !comparison
        && (size < 2
            || (split.inputs.len() > 3
                && !traversal
                && !selection
                && !edits_replacement
                && projection.is_none())
            || (!checks && split.outputs.is_empty())))
        || (checks && size < 3 && !comparison)
    {
        return None;
    }
    if section && hidden.len() < 2 || split.returns == Returns::Always && hidden.is_empty() {
        return None;
    }
    if effect {
        if hidden.len() < 2
            || !syntax.dispatches(last.range, &split, &hidden)
            || caller::only_snapshots(body, &split, barriers)
        {
            return None;
        }
        for usage in &uses {
            if !usage.changed.is_empty()
                || usage
                    .deleted
                    .iter()
                    .any(|id| !dispatch::private_exception(flow, id, &hidden))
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
    // The assignment travels with the range, but contributes no evidence.
    let measurement =
        syntax
            .repeated
            .measurement(syntax, flow, &split, &statements, &uses, &hidden);
    let uncredited = measurement.map(|(index, _)| index);
    let credited = hidden.len() - usize::from(uncredited.is_some());
    let (forwarded, most_statements) =
        syntax.forwarded_parameters(flow, &split, &statements, &uses, uncredited);
    let (guards, guarded_input) = syntax
        .guarded_prefix(&statements, &forwarded)
        .map_or((0, None), |(count, input)| (count, Some(input)));
    let resolved_from = resolution::input(syntax, &split, size);
    let series = products::series(body, &split, barriers, &hidden);
    if (series.is_some() || barriers.collects_in(split.range))
        && products::hidden_writes(body, &split, syntax)
    {
        return None;
    }
    if traversal {
        // A loop is a single producer in feeds_outputs. For three results
        // require evidence from the individual updates inside the loop.
        if !traversal::cohesive(body, &split, &hidden, flow, last_uses) {
            return None;
        }
    } else if ordinary
        && !checks
        && !validated
        && resolved_from.is_none()
        && cursor.is_none()
        && callback.is_none()
    {
        // A few named calls that feed another call already read as a workflow.
        if !builds && statements.iter().all(|st| syntax.calls.contains(&st.range)) {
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
        let enough_locals = credited >= 2
            || (credited == 1
                && (updates >= 2
                    || handles_parameter
                    || related::shared_calculation(
                        syntax,
                        flow,
                        block,
                        &statements,
                        &split,
                        &hidden,
                    )));
        if guards == 0 && !enough_locals && !builds && !selection {
            return None;
        }
        let skip = uncredited.and_then(|i| i.checked_sub(guards)).or_else(|| {
            syntax
                .replaced_default(subject, &split, &statements[guards..])
                .then_some(0)
        });
        // A guarded final call can finish a successful retry. It has no
        // assignment of its own. Still check every producer up to the call.
        let end = size - usize::from(related::finishes_retry(body, &split, &hidden));
        if !feeds_outputs(
            subject,
            &statements[guards..end],
            &uses[guards..end],
            &split.outputs,
            credited,
            skip,
            series.as_ref().map(|(name, _)| *name),
        ) && !configuration::prepares_call(body, &split, &hidden)
        {
            return None;
        }
    }

    let (range, assignment) = match projection {
        Some((extended, assignment)) => (extended, Some(assignment)),
        None => (range, None),
    };
    let (start, end) = whole_lines(source, range, newlines)?;
    let paragraph = usize::from(starts_paragraph(source, range.start()))
        + usize::from(ends_paragraph(source, range.end()));
    let value = if writer.is_some() {
        9
    } else if validated || setup || selection && credited < 2 {
        5
    } else if checks {
        6
    } else {
        4 * credited.min(10)
            + 5 * usize::from(guards > 0 || resolved_from.is_some())
            + paragraph * 3
            + usize::from(
                updates >= 2
                    && (edits_replacement
                        || cursor.is_some()
                        || related::finishes_pair(syntax, &split, &statements, &uses)
                        || (last_uses.changed.is_empty()
                            && !last.is_compound
                            && !uses[size - 2].changed.is_empty())),
            ) * 5
    } + 2 * forwarded.len().min(2);
    // One normalized record pays the same interface cost as a pair.
    let outputs = if record.is_some() {
        2
    } else {
        split.outputs.len()
    };
    let price = split.inputs.len()
        + 4 * outputs.saturating_sub(1)
        + usize::from(
            !last_uses.changed.is_empty()
                && !effect
                && !scoped_effect
                && writer.is_none()
                && !last.is_compound,
        ) * 6;
    if value <= price {
        return None;
    }
    let (is_series, is_record) = (series.is_some(), record.is_some());
    let mut outputs = record
        .or_else(|| series.map(|(_, pair)| pair))
        .unwrap_or(split.outputs);
    if assignment.is_some() {
        hidden.append(&mut outputs);
        hidden.sort();
    }
    let is_known = setup
        || edits_replacement
        || scoped_effect
        || section
        || traversal
        || comparison
        || builds
        || writer.is_some()
        || cursor.is_some()
        || callback.is_some()
        || owned_closure.is_some()
        || resolved_from.is_some()
        || assignment.is_some()
        || returns.is_some()
        || converts.is_some()
        || is_series
        || is_record;
    let op = Operation {
        code: split.code,
        start,
        end,
        inputs: split.inputs,
        outputs,
        assignment,
        mutates: mutation.or(writer).or(cursor).into_iter().collect(),
        edits_replacement,
        returns,
        converts,
        owned_closure,
        callback,
        resolved_from,
        hidden,
        forwarded,
        guarded_input,
        appends_to,
        repeated_call: measurement.map(|(_, name)| format!("len({name})")),
        checks,
        ..Operation::default()
    };
    Some(Candidate {
        range,
        is_known,
        substantive: syntax.substantive_span(statements.iter().map(|st| st.range)),
        op,
        size,
        value: value - price,
    })
}

#[derive(Clone, Default)]
struct Plan {
    score: f64,
    items: Vec<usize>,
}

/// What candidate `i` adds to a plan. A last step is worth more right after
/// another helper, if it works on nothing but the result of that helper.
fn gain(plan: &Plan, i: usize, pool: &[Choice]) -> f64 {
    let inputs = &pool[i].op.inputs;
    let is_supported = pool[i].follows.is_some_and(|before| {
        plan.items.last().is_some_and(|&j| {
            let made = &pool[j].op.outputs;
            pool[j].range.contains_range(before)
                && !inputs.is_empty()
                && inputs.iter().all(|name| made.contains(name))
        })
    });
    if is_supported {
        pool[i].value + evidence::facts::last_step_credit()
    } else {
        pool[i].value
    }
}

fn similar(a: &Plan, b: &Plan, pool: &[Choice]) -> bool {
    a.items.len() == b.items.len()
        && a.items.iter().zip(&b.items).all(|(&x, &y)| {
            let left = &pool[x].op;
            let right = &pool[y].op;
            left.start.abs_diff(right.start) + left.end.abs_diff(right.end) <= 1
        })
}

// Weighted interval scheduling. Keep a short list of distinct alternatives
// at each prefix so the editor never has to reconcile overlapping findings.
fn choose(pool: &[Choice], indices: &[usize], limit: usize) -> Vec<Plan> {
    let mut table = vec![vec![Plan::default()]];
    for (pos, &i) in indices.iter().enumerate() {
        let before =
            indices[..pos].partition_point(|&j| pool[j].range.end() <= pool[i].range.start());
        let mut choices = table[pos].clone();
        for base in &table[before] {
            let gain = gain(base, i, pool);
            if gain > 0.0 {
                let mut next = base.clone();
                next.items.push(i);
                next.score += gain;
                choices.push(next);
            }
        }
        choices.sort_by(|a, b| b.score.total_cmp(&a.score));
        let mut best = Vec::new();
        for p in choices {
            if !best.iter().any(|other| similar(&p, other, pool)) {
                best.push(p);
            }
            if best.len() == limit {
                break;
            }
        }
        table.push(best);
    }
    table.pop().unwrap()
}

fn nested(i: usize, pool: &[Choice]) -> Operation {
    let parent = &pool[i];
    let mut op = parent.op.clone();
    let inside: Vec<_> = (0..i)
        .filter(|&j| {
            let child = &pool[j];
            parent.range.contains_range(child.range)
                && parent
                    .substantive
                    .is_some_and(|span| !child.range.contains_range(span))
                && child.size + 2 <= parent.size
                && child.op.hidden.iter().all(|n| op.hidden.contains(n))
                && child.op.outputs.iter().all(|n| op.hidden.contains(n))
                && child.op.hidden.len() + 2 <= op.hidden.len()
        })
        .collect();
    for &j in &choose(pool, &inside, 1)[0].items {
        op.children.push(nested(j, pool));
    }
    op
}

/// What the rules make of one function.
#[derive(Default)]
struct Recognized<'a> {
    barriers: Option<scope::ScopeBarriers<'a>>,
    /// A plan for the whole function, which no other range can join.
    group: Option<Vec<Operation>>,
    /// Calls of one shared helper. Everything else has to go around them.
    updates: Option<Vec<Operation>>,
    pool: Vec<Choice>,
}

/// Look for operations that one of the rules knows.
fn recognize<'a>(
    node: &'a StmtFunctionDef,
    flow: &'a Dataflow,
    scopes: &scope::Scopes<'a>,
    source: &'a str,
    newlines: &[usize],
) -> Option<Recognized<'a>> {
    let mut syntax = Syntax {
        function_name: Some(node.name.as_str()),
        shadows_measurement: scopes.shadows_measurement(),
        ..Syntax::default()
    };
    syntax.visit_body(&node.body);
    if syntax.sensitive || syntax.waits && syntax.yields.is_empty() {
        return None;
    }
    if !syntax.yields.is_empty() {
        let found = branch_bodies::generators::find(node, &syntax, scopes, source, newlines);
        let is_known = found.iter().any(|c| c.is_known);
        let mut pool: Vec<_> = found.into_iter().map(Choice::from).collect();
        if is_known {
            // Leaving out one of these branches is not another way to split.
            pool.sort_by_key(|c| c.range.end());
            let all: Vec<_> = (0..pool.len()).collect();
            let plan = choose(&pool, &all, 1).swap_remove(0);
            return Some(Recognized {
                group: Some(plan.items.iter().map(|&i| pool[i].op.clone()).collect()),
                ..Recognized::default()
            });
        }
        return Some(Recognized {
            pool,
            ..Recognized::default()
        });
    }
    syntax.lists.retain_local_lists(flow);
    syntax.mapping_sections = mapping_sections::Sections::find(&node.body, &syntax);
    let barriers = scopes.barriers(node, flow, &syntax);
    let body = flow.blocks.first()?;
    let substantive = syntax.substantive_span(body.statements.iter().map(|st| st.range))?;
    let mut subject = Subject::new(source, flow);
    subject.guarded_result = resolution::guarded_result(&node.body);
    let useful = |c: &Candidate| {
        let misleads = |call: &TextRange| c.range.contains_range(*call);
        !caller::would_empty_or_fragment_caller(node, &c.op, c.range)
            && !syntax.counts_callers.iter().any(misleads)
    };
    let mut pool = Vec::new();
    for block in flow.blocks.iter().filter(|b| b.statements.len() <= 120) {
        for split in subject.find_candidates(block) {
            if split.range.contains_range(substantive) {
                continue;
            }
            let found = candidate(
                &node.body, &syntax, &barriers, &subject, block, split, newlines,
            );
            if let Some(c) = found.filter(useful) {
                let complete =
                    postconditions::finish(&c, &syntax, &barriers, &subject, block, newlines)
                        .filter(|next| !next.range.contains_range(substantive) && useful(next));
                pool.push(complete.unwrap_or(c));
            }
        }
    }
    sections::keep_complete_sections(&mut pool);
    resolution::keep_substantial_lookups(&mut pool, &syntax, body);
    // Each exit is useful alongside its peers. Never rank a subset
    // of the alternatives as independent helper suggestions.
    let group = reuse::plan(&node.body, &syntax, &subject, &barriers, newlines)
        .or_else(|| strategies::plan(&node.body, &syntax, &subject, &barriers, newlines))
        .or_else(|| branch_bodies::dispatch(&node.body, &syntax, &subject, &barriers, newlines))
        .or_else(|| passes::plan(&node.body, &syntax, &subject, &barriers, newlines));
    let updates = reuse::record_updates(&node.body, &syntax, &subject, &barriers, newlines)
        .or_else(|| configuration::parallel(&node.body, &syntax, &subject, &barriers, newlines))
        .or_else(|| printing::sections(&node.body, &syntax, &subject, &barriers, newlines));
    Some(Recognized {
        group,
        updates,
        pool: pool.into_iter().map(Choice::from).collect(),
        barriers: Some(barriers),
    })
}

/// A function with fewer statements than this is easy to follow as it is.
const SHORT_FUNCTION: usize = 17;

/// A helper with more than this share of the lines is the function itself.
const LARGEST_SHARE: f64 = 0.85;

impl Recognized<'_> {
    /// Add the ranges that evidence speaks for.
    ///
    /// Knowing what an operation does beats any evidence. A range that only
    /// looks like an operation is the weakest reason to suggest it, so it only
    /// fills the gaps.
    fn combine(
        mut self,
        node: &StmtFunctionDef,
        flow: &Dataflow,
        source: &str,
        weighed: impl FnOnce() -> Vec<Choice>,
    ) -> Self {
        let is_known = self.group.is_some()
            || self.updates.is_some()
            || self.pool.iter().any(|c| c.value >= KNOWN);
        let statements: usize = flow.blocks.iter().map(|b| b.statements.len()).sum();
        if is_known || statements < SHORT_FUNCTION {
            return self;
        }
        let largest = LARGEST_SHARE * evidence::count_lines(source, flow) as f64;
        let mut pool: Vec<_> = weighed()
            .into_iter()
            .filter(|c| {
                let lines = c.op.end - c.op.start + 1;
                lines as f64 <= largest || self.pool.iter().any(|other| overlaps(c, other))
            })
            .filter(|c| !caller::would_empty_or_fragment_caller(node, &c.op, c.range))
            .filter(|c| {
                !self
                    .barriers
                    .as_ref()
                    .is_some_and(|b| b.pins(c.range, &c.op.outputs))
            })
            .filter(|c| {
                // Part of a branch is a worse helper than the whole `if`, if
                // all of its branches change the same object.
                !self.pool.iter().any(|whole| {
                    !whole.op.mutates.is_empty() && whole.range.contains_range(c.range)
                })
            })
            .collect();
        self.pool.retain(|c| {
            !pool
                .iter()
                .any(|other| other.value > 0.0 && overlaps(c, other))
        });
        self.pool.append(&mut pool);
        self
    }
}

fn overlaps(left: &Choice, right: &Choice) -> bool {
    left.range.start() < right.range.end() && right.range.start() < left.range.end()
}

#[derive(Debug, thiserror::Error)]
pub enum AnalysisError {
    #[error(transparent)]
    Parse(#[from] ruff_python_parser::ParseError),
    #[error("line {line}: invalid wanna-split ignore: {message}")]
    Directive { line: usize, message: String },
}

pub fn analyze(source: &str, maximum: usize) -> Result<Vec<Finding>, AnalysisError> {
    analyze_with_rules(source, maximum, |_| true, true)
}

/// Apply the same suppression policy to the winning plan and its alternatives.
pub fn analyze_with_rules(
    source: &str,
    maximum: usize,
    enabled: impl Fn(Code) -> bool,
    respect_inline_ignores: bool,
) -> Result<Vec<Finding>, AnalysisError> {
    analyze_module(source, maximum, enabled, respect_inline_ignores, false)
}

/// Also suggest blocks that could move if one statement left them first.
///
/// Such an operation says so in [`Operation::reorder`]. It is only there if it
/// leaves fewer names in the function than the plan of [`analyze_with_rules`].
pub fn analyze_with_reordering(
    source: &str,
    maximum: usize,
    enabled: impl Fn(Code) -> bool,
    respect_inline_ignores: bool,
) -> Result<Vec<Finding>, AnalysisError> {
    analyze_module(source, maximum, enabled, respect_inline_ignores, true)
}

/// A parsed file, as all of its functions see it.
struct Module<'a> {
    source: &'a str,
    body: &'a [Stmt],
    tokens: &'a Tokens,
    newlines: Vec<usize>,
    scopes: scope::Scopes<'a>,
}

impl<'a> Module<'a> {
    fn new(source: &'a str, parsed: &'a Parsed<ModModule>) -> Self {
        let body = &parsed.syntax().body;
        Self {
            source,
            body,
            tokens: parsed.tokens(),
            newlines: source.match_indices('\n').map(|(i, _)| i).collect(),
            scopes: scope::Scopes::new(body),
        }
    }

    fn line(&self, offset: TextSize) -> usize {
        self.newlines
            .partition_point(|&pos| pos < offset.to_usize())
            + 1
    }

    /// Get the lines of a statement that shares them with no other code.
    fn lines(&self, stmt: &Stmt) -> Option<Lines> {
        let (start, end) = whole_lines(self.source, stmt.range(), &self.newlines)?;
        Some(Lines { start, end })
    }

    /// Get the best plans for one function, before any rule is ignored.
    fn plan(
        &self,
        node: &StmtFunctionDef,
        flow: &Dataflow,
        enclosing: &HashSet<String>,
        maximum: usize,
    ) -> Vec<Vec<Operation>> {
        let (source, newlines) = (self.source, &self.newlines);
        let cautious = dataflow::trace_for_planning(node);
        let recognized =
            recognize(node, &cautious, &self.scopes, source, newlines).unwrap_or_default();
        // Short or already recognized functions never consult the evidence pass.
        let weighed = || evidence::choices(source, self.tokens, newlines, node, flow, enclosing);
        let Recognized {
            group,
            updates,
            mut pool,
            ..
        } = recognized.combine(node, flow, source, weighed);
        // Rank independent operations around groups that belong together.
        if let Some(sites) = &updates {
            pool.retain(|c| {
                sites
                    .iter()
                    .all(|s| c.op.end < s.start || c.op.start > s.end)
            });
        }
        pool.sort_by_key(|c| c.range.end());
        let ranked = choose(&pool, &(0..pool.len()).collect::<Vec<_>>(), maximum)
            .into_iter()
            .filter(|p| p.score > 0.0 || updates.is_some())
            .map(|p| {
                let mut plan: Vec<_> = p.items.iter().map(|&i| nested(i, &pool)).collect();
                if let Some(sites) = &updates {
                    plan.extend_from_slice(sites);
                    plan.sort_by_key(|op| op.start);
                }
                plan
            });
        group.into_iter().chain(ranked).take(maximum).collect()
    }
}

fn analyze_module(
    source: &str,
    maximum: usize,
    enabled: impl Fn(Code) -> bool,
    respect_inline_ignores: bool,
    allow_reordering: bool,
) -> Result<Vec<Finding>, AnalysisError> {
    let parsed = parse_module(source)?;
    let module = Module::new(source, &parsed);
    let ignores = if respect_inline_ignores {
        ignores::Ignores::new(source, &parsed, &module.newlines)
    } else {
        ignores::Ignores::default()
    };
    for (line, selector) in ignores.selectors() {
        Code::validate_selector(selector)
            .map_err(|message| AnalysisError::Directive { line, message })?;
    }
    if maximum == 0 {
        return Ok(vec![]);
    }
    let mut findings = vec![];
    let mut around = evidence::Scopes::default();
    for function in find_functions(module.body) {
        let node = function.node;
        let flow = dataflow::trace(node);
        let enclosing = around.enter(node, &flow);
        let mut found = module.plan(node, &flow, &enclosing, maximum);
        if allow_reordering {
            reordering::extend(&mut found, node, &module);
        }
        // Filtering before ranking would simply move a suppressed boundary
        // by a statement or replace it with a lower-ranked alternative.
        let mut plans = Vec::new();
        for mut plan in found {
            rules::filter(&mut plan, node, &ignores, &enabled);
            if !plan.is_empty() && !plans.contains(&plan) {
                plans.push(plan);
            }
        }
        if !plans.is_empty() {
            findings.push(Finding {
                function: function.name,
                plans,
            });
        }
    }
    Ok(findings)
}

fn describe(
    text: &mut String,
    op: &Operation,
    style: Style,
    depth: usize,
    source: Option<&preview::Source<'_>>,
) {
    let indent = "  ".repeat(depth);
    let result = if let Some(write) = &op.assignment {
        format!(
            "{} = helper(...) in the caller (return {} from the helper)",
            write.target, write.value
        )
    } else if let (Some(flag), [output]) = (&op.success_flag, op.outputs.as_slice()) {
        format!(
            "{flag}, {output} = helper(...) in the caller, then return immediately if not {flag}"
        )
    } else if let Some(early) = &op.early_result {
        let result = &early.result;
        match &early.flag {
            Some(flag) => format!(
                "{flag}, {result} = helper(...) in the caller, then return {result} if {flag}"
            ),
            None => format!(
                "{result} = helper(...) in the caller, then return {result} if it is not None"
            ),
        }
    } else if op.yield_from {
        format!("yield from helper({})", op.inputs.join(", "))
    } else if op.returns_or_none {
        format!(
            "return helper({}) (fall through to None in the helper)",
            op.inputs.join(", ")
        )
    } else if op.reuse.is_some() && !op.outputs.is_empty() {
        format!(
            "{} = shared_helper({})",
            op.outputs.join(", "),
            op.inputs.join(", ")
        )
    } else if op.reuse.is_some() && !op.mutates.is_empty() {
        format!("shared_helper({})", op.inputs.join(", "))
    } else if op.returns_branch {
        format!(
            "return helper({}) in the caller (preserve all returns and any exception handlers)",
            op.inputs.join(", ")
        )
    } else if op.fallback_none {
        format!(
            "{} or None (keep the try boundary and return None only on the handled failure)",
            op.outputs.join(", ")
        )
    } else if op.reuse.is_some() {
        format!("return shared_helper({})", op.inputs.join(", "))
    } else if let Some(input) = &op.converts {
        format!(
            "return helper({input}) in the caller (keep the empty and converted results together)"
        )
    } else if let Some(name) = &op.returns {
        format!("return helper(...) in the caller (keep return {name} in the helper)")
    } else if let Some(base) = &op.fills {
        format!("return helper(...) in this branch (fill {base} on success)")
    } else if let Some(list) = &op.appends_to {
        let mut action = format!("append to {list} in place");
        if let [output] = op.outputs.as_slice() {
            write!(action, " and return {output}").unwrap();
        }
        action
    } else if op.checks {
        "validate in order, preserving exceptions".to_owned()
    } else if op.print_section {
        "print the empty message or the formatted rows".to_owned()
    } else if op.outputs.is_empty() {
        "call for side effects in place".to_owned()
    } else {
        op.outputs.join(", ")
    };
    let message = format!(
        "{} Lines {}-{}{}: ({}) -> {result}",
        op.code.name(),
        op.start,
        op.end,
        op.reorder
            .as_ref()
            .map(Reorder::exception)
            .unwrap_or_default(),
        op.inputs.join(", ")
    );
    if let Some(source) = source {
        source.write_block(text, op, &message);
    } else {
        writeln!(text, "{indent}{message}").unwrap();
    }
    if let Some(reorder) = &op.reorder {
        writeln!(text, "{indent}  {}", reorder.instruction(op.start, op.end)).unwrap();
    }
    if let (Some(target), [record]) = (&op.caller_append, op.outputs.as_slice()) {
        writeln!(
            text,
            "{indent}  Keep repeated lookups in their original branches and preserve the := test for the optional field. Return {record} on success. Only then evaluate {target}.append({record}) in the caller at the same indentation as the helper call."
        )
        .unwrap();
    }
    if let (Some(flag), [output]) = (&op.success_flag, op.outputs.as_slice()) {
        writeln!(text, "{indent}  In the helper, change each bare return to return False, None. End with return True, {output}. Test only {flag} in the caller, since the value itself may be None.").unwrap();
    }
    if op
        .early_result
        .as_ref()
        .is_some_and(|early| early.flag.is_some())
    {
        writeln!(text, "{indent}  In the helper, change each return value to return True, value. End with return False, None. A result of None is not enough to tell, because the original can return None here too.").unwrap();
    }
    if let Some(call) = &op.repeated_call {
        writeln!(
            text,
            "{indent}  Copy the setup and loop verbatim into this helper. Execute the unused {call} assignment exactly once BEFORE the loop, even when the collection is empty. Keep the second {call} call at its original position inside the loop. Preserve the original iteration and append operations."
        )
        .unwrap();
    }
    if op.complete_scans {
        writeln!(
            text,
            "{indent}  Run both loops in order. Evaluate every test, including repeated ones, before returning either flag."
        )
        .unwrap();
    }
    if let Some(closure) = &op.owned_closure {
        writeln!(
            text,
            "{indent}  Move the nested function {} and all its calls together. Keep its captures ({}) bound in the helper. Preserve the order of in-place updates.",
            closure.name, closure.captures.join(", ")
        ).unwrap();
    }
    if op.edits_replacement {
        writeln!(text, "{indent}  Keep the initial call and apply each conditional edit to its result in order. The result may share state with the input. Assign it back in the caller only after the helper succeeds.").unwrap();
    }
    if !op.mutates.is_empty() {
        writeln!(
            text,
            "{indent}  Pass {} directly. Keep in-place changes on the original object in their current order.",
            op.mutates.join(", ")
        )
        .unwrap();
    }
    if !op.local_functions.is_empty() {
        let names = op.local_functions.join(", ");
        writeln!(
            text,
            "{indent}  Keep local functions in the helper: {names}."
        )
        .unwrap();
    }
    if let Some(callback) = &op.callback {
        writeln!(text, "{indent}  Return the original callable or the nested {} with its captures ({}). Keep the calls in the caller.", callback.name, callback.captures.join(", ")).unwrap();
    }
    if style != Style::Ranges {
        if let Some(input) = &op.resolved_from {
            writeln!(
                text,
                "{indent}  Keep the initial value from {input}, each fallback, the check and the conversion together. Preserve later attempts under their original conditions and exception handlers, even when an earlier attempt succeeds."
            )
            .unwrap();
        }
        if op.returns.is_some() && op.reuse.is_none() {
            writeln!(
                text,
                "{indent}  Keep the earlier decisions in the caller. Move the entire final step together, preserving conditional assignments and the order and number of calls."
            )
            .unwrap();
        }
        if op.outputs.len() >= 2
            && op.inputs.len() == op.outputs.len() + 1
            && op.outputs.iter().all(|n| op.inputs.contains(n))
        {
            writeln!(text, "{indent}  Return the normalized values together. Preserve the order of checks and exception handling before replacing the caller's bindings.").unwrap();
        } else if op.outputs.len() == 3 {
            writeln!(
                text,
                "{indent}  Return all three values from one traversal. Keep the defaults for empty input and preserve the order of lookups, updates and any early stops. Leave the decision that uses the result in the caller."
            )
            .unwrap();
        }
        if op.outputs.len() > 3 {
            writeln!(
                text,
                "{indent}  Return the fields in their original unpacking order. Keep the selection, defaults and conversions together, consuming iterators in the same order."
            )
            .unwrap();
        }
        if let Some(input) = &op.guarded_input {
            writeln!(text, "{indent}  Keep the checks on {input} and the calculation they protect together in one helper. The caller only passes {input} through.").unwrap();
        } else if !op.forwarded.is_empty() {
            writeln!(
                text,
                "{indent}  The caller only needs to pass {} to this helper.",
                op.forwarded.join(", ")
            )
            .unwrap();
        }
        if let [name] = op.outputs.as_slice() {
            if op.inputs.contains(name) && !op.edits_replacement && op.reuse.is_none() {
                writeln!(
                    text,
                    "{indent}  In the same block, pass in {name} and assign the result back to {name}. Preserve the order and number of calls."
                )
                .unwrap();
            }
        }
        if !op.changed.is_empty() {
            writeln!(
                text,
                "{indent}  This may change {} in place. The caller sees that without a result.",
                op.changed.join(", ")
            )
            .unwrap();
        }
    }
    if matches!(style, Style::Caller | Style::Deep) && !op.hidden.is_empty() {
        writeln!(text, "{indent}  Keep internal: {}", op.hidden.join(", ")).unwrap();
    }
}

/// Give optional inner operations their own scope. Merely indenting three
/// ranges in the same list made editors promote the inner calls to the caller.
fn describe_children(
    text: &mut String,
    op: &Operation,
    depth: usize,
    source: Option<&preview::Source<'_>>,
) {
    if op.children.is_empty() {
        return;
    }
    let indent = "  ".repeat(depth);
    if source.is_some() {
        text.push('\n');
    }
    writeln!(
        text,
        "{indent}Inside the private helper for lines {}-{} only",
        op.start, op.end
    )
    .unwrap();
    let intermediates: Vec<_> = op
        .children
        .iter()
        .enumerate()
        .flat_map(|(i, child)| {
            child.outputs.iter().filter(move |name| {
                op.hidden.contains(name)
                    && op.children[i + 1..]
                        .iter()
                        .any(|next| next.inputs.contains(name))
            })
        })
        .map(String::as_str)
        .collect();
    if !intermediates.is_empty() {
        writeln!(
            text,
            "{indent}  Keep {} in this helper. Pass these values between its steps here.",
            intermediates.join(", ")
        )
        .unwrap();
    }
    for child in &op.children {
        describe(text, child, Style::Deep, depth + 1, source);
    }
    for child in &op.children {
        describe_children(text, child, depth + 1, source);
    }
}

pub fn render(findings: &[Finding], style: Style) -> String {
    render_next(findings, style, &mut HashSet::new())
}

/// Render one file of a longer report. `shown` holds the advice that earlier
/// files already printed, so that a reader gets each piece of it only once.
pub fn render_next(
    findings: &[Finding],
    style: Style,
    shown: &mut HashSet<&'static str>,
) -> String {
    render_report(findings, style, None, shown)
}

fn render_report(
    findings: &[Finding],
    style: Style,
    source: Option<&preview::Source<'_>>,
    shown: &mut HashSet<&'static str>,
) -> String {
    let mut text = String::new();
    if findings.is_empty() {
        return text;
    }
    let mut guidance = |message: &'static str| {
        if shown.insert(message) {
            text.push_str(message);
        }
    };
    guidance("wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.\n");
    if style == Style::Outline {
        guidance("Try outlining each range below as one private function. Keep the remaining workflow together in the caller. Give each call a specific verb and object so the reader knows its result, rule or side effect without opening it. Choose descriptive names for intermediate results. Keep the order of arguments consistent with the caller. Avoid further splitting and preserve useful explanations. Leave a range inline if extraction obscures the decision.\n");
    } else if style == Style::Review {
        guidance("These ranges are evidence of related work, not required edits. Read the result from the entry point: keep policies, units, defaults and the order of effects easy to find. Give each substantial step a precise name. Simplify the implementation inside each step too. Prefer a short linear sequence over tiny helpers. Choose natural argument order and names rather than copying the interface list literally.\n");
    } else if style != Style::Ranges {
        guidance("Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.\n");
    }
    if style == Style::Deep
        && findings
            .iter()
            .flat_map(|f| &f.plans)
            .flatten()
            .any(|op| !op.children.is_empty())
    {
        guidance(
            "Consider the outer operation first. Its caller sees one call for the entire range. \
             Further splits are optional and belong inside that operation. If you skip a parent, skip its children.\n",
        );
    }
    for finding in findings {
        if source.is_none() {
            writeln!(text, "{}", finding.function).unwrap();
        } else if !text.is_empty() {
            text.push('\n');
        }
        if finding.plans.len() > 1 {
            text.push_str("Choose at most one plan. Never combine alternatives.\n");
        }
        for (i, plan) in finding.plans.iter().enumerate() {
            if source.is_some() {
                if i > 0 {
                    text.push('\n');
                }
                writeln!(
                    text,
                    "{} · Plan {} of {}",
                    finding.function,
                    i + 1,
                    finding.plans.len()
                )
                .unwrap();
            } else {
                writeln!(text, "Plan {}", i + 1).unwrap();
            }
            if plan
                .iter()
                .any(|op| op.reuse.is_some() && !op.outputs.is_empty())
            {
                text.push_str("Use one shared private helper for the repeated loops and final conversions only. Keep each initializer in the caller before reading its source. Complete each call and assignment before starting the next.\n");
            } else if let Some(update) = plan
                .iter()
                .find(|op| op.reuse.is_some() && !op.mutates.is_empty())
            {
                text.push_str("Use one shared private helper for the repeated updates only. Keep each loop and its following call together. Call it at each original site, leaving intervening work in place.\n");
                if let [_, shared @ ..] = update.inputs.as_slice() {
                    if !shared.is_empty() {
                        writeln!(text, "A nested helper can capture {} and take just the object being updated.", shared.join(", ")).unwrap();
                    }
                }
            } else if plan.iter().any(|op| op.reuse.is_some()) {
                text.push_str("Use one shared private helper for all the following ranges. The same operation uses different local names. Keep each call at its original return site, with its own input. Preserve the loop, filtering and return conversion.\n");
            }
            if plan.iter().any(|op| op.fills.is_some()) {
                text.push_str("Keep selection and setup in the caller. Give each listed branch its own helper. Keep each rejection with the fields set on success.\n");
            }
            if plan.iter().any(|op| op.print_section) {
                text.push_str("Leave separators in the caller. In each print helper, keep option reads, formatting and sorting in their original branch and order.\n");
            }
            if plan.iter().any(|op| op.yield_from) {
                text.push_str("Keep each if test in the caller. Move each listed body, including leading comments, to one helper. Use yield from for generator bodies so stopping early preserves the timing of calls, yields and errors.\n");
            }
            if plan.iter().any(|op| op.returns_or_none) {
                text.push_str("Keep the if and else in the caller. Return the first helper's result directly. After the updates, keep the final return None in the caller.\n");
            }
            let nested = style == Style::Deep && plan.iter().any(|op| !op.children.is_empty());
            if nested && source.is_none() {
                writeln!(text, "Calls in {}", finding.function).unwrap();
            }
            for op in plan {
                describe(&mut text, op, style, 0, source);
            }
            if nested {
                for op in plan {
                    describe_children(&mut text, op, 0, source);
                }
            }
        }
    }
    text
}
