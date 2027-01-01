//! Look for blocks that could move if one statement left them first.
//!
//! Every other suggestion is a run of neighboring statements, so a helper
//! never changes their order. Here one statement in the middle moves to the
//! nearest edge of the block. The function is written again with the statement
//! at that place and goes through the whole planner, so what remains has to
//! meet every rule that an ordinary suggestion does.
mod caller;
mod proof;
mod text;

use super::{evidence, find_functions, parse_module, Module, Operation, Subject};
use crate::dataflow::{self, Block, Dataflow};
use crate::functions::skip_docstring;
use caller::Caller;
pub use proof::Safety;
use proof::{Piece, Proof};
use ruff_python_ast::statement_visitor::{self, StatementVisitor};
use ruff_python_ast::{Stmt, StmtFunctionDef};
use ruff_text_size::Ranged;
use serde::Serialize;
use std::collections::BTreeSet;
use text::Text;

/// The same limit as for every other suggestion.
const LONGEST_BLOCK: usize = 120;

/// Every statement that could move means planning the function again. Longer
/// functions would take minutes, and have enough to split without this.
const LONGEST_FUNCTION: usize = 300;

/// The edge of the block that a statement moves to.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Side {
    Before,
    After,
}

/// Original line numbers, including both ends.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
pub struct Lines {
    pub start: usize,
    pub end: usize,
}

impl Lines {
    /// Write `line 4` or `lines 4-6`.
    fn describe(self) -> String {
        if self.start == self.end {
            format!("line {}", self.start)
        } else {
            format!("lines {}-{}", self.start, self.end)
        }
    }

    pub(super) fn contains(self, line: usize) -> bool {
        (self.start..=self.end).contains(&line)
    }
}

/// The one statement that has to leave a block before the rest can move.
#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct Reorder {
    #[serde(flatten)]
    pub lines: Lines,
    pub to: Side,
    /// The lines that the statement used to run after, or before.
    pub passes: Lines,
    pub safety: Safety,
    pub reason: String,
}

impl Reorder {
    /// Name the gap in the range of the helper.
    pub(super) fn exception(&self) -> String {
        let Lines { start, end } = self.lines;
        if start == end {
            format!(" except {start}")
        } else {
            format!(" except {start}-{end}")
        }
    }

    /// Say what to do before moving the lines from `start` to `end`.
    pub(super) fn instruction(&self, start: usize, end: usize) -> String {
        let moved = self.lines.describe();
        let passed = self.passes.describe();
        let (place, now, before) = match self.to {
            Side::Before => (format!("above line {start}"), "before", "after"),
            Side::After => (format!("below line {end}"), "after", "before"),
        };
        let reason = &self.reason;
        match self.safety {
            Safety::Proven => format!("First move {moved} {place}. Proven safe: {reason}."),
            Safety::Review => format!(
                "First move {moved} {place}. Needs review: {reason}. It would run {now} {passed} instead of {before}."
            ),
        }
    }
}

/// Improve the best plan with what one moved statement makes possible.
///
/// A suggestion that keeps every line in order is worth more than one that
/// does not. So a reordering only counts as better if fewer local names are
/// left in the caller, over the whole plan.
pub(super) fn extend(plans: &mut Vec<Vec<Operation>>, node: &StmtFunctionDef, module: &Module) {
    let mut plan = plans.first().cloned().unwrap_or_default();
    let length = module.line(node.end()) - module.line(node.start()) + 1;
    // Helpers that belong together already decide what the caller looks like.
    if length > LONGEST_FUNCTION || !plan.iter().all(stands_alone) {
        return;
    }
    let flow = dataflow::trace_for_planning(node);
    let caller = Caller::new(module, node, &flow);
    let found = find(node, &flow, module, &caller, &caller.find_names(&plan));
    let mut has_changed = false;
    // Whoever follows a plan should only have to review a move if there is no
    // proven one that does as much.
    for safety in [Safety::Proven, Safety::Review] {
        while let Some(better) = found
            .iter()
            .filter(|op| op.reorder.as_ref().is_some_and(|r| r.safety == safety))
            .filter_map(|op| replace(&plan, op))
            .min_by_key(|next| rank(&caller, next))
            .filter(|next| caller.find_names(next).len() < caller.find_names(&plan).len())
        {
            plan = better;
            has_changed = true;
        }
    }
    if !has_changed {
        return;
    }
    match plans.first_mut() {
        Some(best) => *best = plan,
        None => plans.push(plan),
    }
}

/// Order plans by the names left in the caller. Passing fewer values and
/// moving a statement past fewer lines only break ties.
fn rank(caller: &Caller, plan: &[Operation]) -> (usize, usize, usize) {
    let crossing = plan
        .iter()
        .map(|op| op.inputs.len() + op.outputs.len())
        .sum();
    let distance = plan
        .iter()
        .filter_map(|op| op.reorder.as_ref())
        .map(|reorder| reorder.passes.end - reorder.passes.start)
        .sum();
    (caller.find_names(plan).len(), crossing, distance)
}

/// Put `op` into a plan instead of the suggestions that it overlaps.
fn replace(plan: &[Operation], op: &Operation) -> Option<Vec<Operation>> {
    let (replaced, mut next): (Vec<_>, Vec<_>) = plan
        .iter()
        .cloned()
        .partition(|old| old.start <= op.end && op.start <= old.end);
    let needs_review = op
        .reorder
        .as_ref()
        .is_some_and(|reorder| reorder.safety == Safety::Review);
    // Nobody should lose a suggestion that is safe as it is.
    if needs_review && !replaced.is_empty() {
        return None;
    }
    next.push(op.clone());
    next.sort_by_key(|op| op.start);
    Some(next)
}

/// Check that a suggestion makes sense without the others in its plan.
fn stands_alone(op: &Operation) -> bool {
    op.reuse.is_none()
        && op.fills.is_none()
        && !op.yield_from
        && !op.returns_or_none
        && !op.print_section
}

/// A simple statement with neighbors on both sides.
struct Middle<'a> {
    suite: &'a [Stmt],
    /// Every statement of its block that has lines of its own, by position.
    rows: &'a [Option<Lines>],
    block: &'a Block,
    index: usize,
}

/// Get everything that one moved statement makes possible.
fn find(
    node: &StmtFunctionDef,
    flow: &Dataflow,
    module: &Module,
    caller: &Caller,
    left: &BTreeSet<&str>,
) -> Vec<Operation> {
    let subject = Subject::new(module.source, flow);
    let proof = Proof::new(&subject, module.source);
    let text = Text::new(module, node);
    let mut suites = Suites::default();
    suites.visit_body(skip_docstring(&node.body));
    let mut found = Vec::new();

    for block in &flow.blocks {
        let count = block.statements.len();
        let suite = suites.0.iter().find(|suite| {
            suite
                .first()
                .is_some_and(|stmt| stmt.range() == block.statements[0].range)
        });
        let Some(suite) = suite.filter(|_| (3..=LONGEST_BLOCK).contains(&count)) else {
            continue;
        };
        let rows: Vec<_> = suite.iter().map(|stmt| module.lines(stmt)).collect();
        for index in 1..count - 1 {
            let middle = Middle {
                suite,
                rows: &rows,
                block,
                index,
            };
            if proof.may_leave(middle.piece(index)) {
                let altered = proof.list_altered(&block.statements[index]);
                let possible = middle.search(&proof, &text, |within, moved| {
                    caller.is_split_by(left, within, moved)
                });
                // If only the helper uses the result then the statement belongs
                // to it. The planner has already judged the block as a whole.
                found.extend(possible.into_iter().filter(|op| {
                    let block = Lines {
                        start: op.start,
                        end: op.end,
                    };
                    caller.is_mentioned_outside(&altered, block)
                }));
            }
        }
    }
    found
}

impl Middle<'_> {
    fn piece(&self, index: usize) -> Piece<'_> {
        Piece {
            stmt: &self.suite[index],
            statement: &self.block.statements[index],
        }
    }

    /// Get the first statement of the longest run around this one in which
    /// every statement has lines of its own.
    fn find_first(&self) -> usize {
        let before = self.rows[..self.index].iter().rev();
        self.index - before.take_while(|row| row.is_some()).count()
    }

    fn find_last(&self) -> usize {
        let after = self.rows[self.index + 1..].iter();
        self.index + after.take_while(|row| row.is_some()).count()
    }

    /// Move the statement as far as it can go in both directions.
    fn search(
        &self,
        proof: &Proof,
        text: &Text,
        could_help: impl Fn(Lines, Lines) -> bool,
    ) -> Vec<Operation> {
        let passes = |&other: &usize| {
            self.rows[other].is_some() && proof.commutes(self.piece(self.index), self.piece(other))
        };
        let first = (0..self.index).rev().take_while(passes).last();
        let last = (self.index + 1..self.suite.len()).take_while(passes).last();
        [(Side::Before, first), (Side::After, last)]
            .into_iter()
            .filter_map(|(side, edge)| {
                let edge = edge?;
                let (from, to) = match side {
                    Side::Before => (edge, self.find_last()),
                    Side::After => (self.find_first(), edge),
                };
                let within = Lines {
                    start: self.rows[from]?.start,
                    end: self.rows[to]?.end,
                };
                could_help(within, self.rows[self.index]?)
                    .then(|| self.try_side(proof, text, side, edge))?
            })
            .collect()
    }

    /// Ask the planner about the function with the statement at `edge`.
    fn try_side(&self, proof: &Proof, text: &Text, side: Side, edge: usize) -> Option<Operation> {
        let (op, near) = self.ask(text, side, edge)?;
        // Blocks often end before the last place that the statement could go.
        // Ask again about the place that the suggestion is going to name.
        let op = if near == edge {
            op
        } else {
            let (again, same) = self.ask(text, side, near)?;
            (same == near && (again.start, again.end) == (op.start, op.end)).then_some(again)?
        };
        let (from, to) = match side {
            Side::Before => (near, self.index - 1),
            Side::After => (self.index + 1, near),
        };
        let passes = Lines {
            start: self.rows[from]?.start,
            end: self.rows[to]?.end,
        };
        let (safety, reason) = proof.judge(self.piece(self.index));
        Some(Operation {
            reorder: Some(Reorder {
                lines: self.rows[self.index]?,
                to: side,
                passes,
                safety,
                reason,
            }),
            ..op
        })
    }

    /// Get the suggestion that closes the gap, and the statement at its edge.
    fn ask(&self, text: &Text, side: Side, edge: usize) -> Option<(Operation, usize)> {
        let moved = self.rows[self.index]?;
        let place = match side {
            // Blank lines and comments stay with the statement below them.
            Side::Before => match edge.checked_sub(1) {
                Some(previous) => text::Place::Below(self.rows[previous]?.end),
                None => text::Place::Above(self.rows[edge]?.start),
            },
            Side::After => match self.rows.get(edge + 1) {
                Some(next) => text::Place::Above((*next)?.start),
                None => text::Place::Below(self.rows[edge]?.end),
            },
        };
        let text = text.with_moved(moved, place);
        let plan = best_plan(&text)?;
        plan.into_iter().find_map(|op| {
            // Lines that still have the statement inside need no reordering.
            let is_inside = text
                .originals(op.start, op.end)
                .any(|line| moved.contains(line));
            let op = text.restore(op, moved);
            let first = self
                .rows
                .iter()
                .position(|row| row.is_some_and(|row| row.start == op.start))?;
            let last = self
                .rows
                .iter()
                .rposition(|row| row.is_some_and(|row| row.end == op.end))?;
            let is_around = first < self.index && self.index < last;
            let near = match side {
                Side::Before => first,
                Side::After => last,
            };
            (!is_inside && is_around && stands_alone(&op)).then_some((op, near))
        })
    }
}

/// Plan the function of `text` from scratch.
fn best_plan(text: &Text) -> Option<Vec<Operation>> {
    let source = text.join();
    let parsed = parse_module(&source).ok()?;
    let module = Module::new(&source, &parsed);
    let mut around = evidence::Scopes::default();
    for function in find_functions(module.body) {
        let node = function.node;
        let flow = dataflow::trace(node);
        let enclosing = around.enter(node, &flow);
        if module.line(node.name.start()) == text.header() {
            return module.plan(node, &flow, &enclosing, 1).into_iter().next();
        }
    }
    None
}

/// Every suite of one function, without those of functions and classes in it.
#[derive(Default)]
struct Suites<'a>(Vec<&'a [Stmt]>);

impl<'a> StatementVisitor<'a> for Suites<'a> {
    fn visit_body(&mut self, body: &'a [Stmt]) {
        self.0.push(body);
        for stmt in body {
            if !matches!(stmt, Stmt::FunctionDef(_) | Stmt::ClassDef(_)) {
                statement_visitor::walk_stmt(self, stmt);
            }
        }
    }
}
