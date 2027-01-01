//! Name the outcome of one branch, even if some paths through it carry on.
//!
//! The condition stays in the caller. Only a whole suite of an `if` qualifies,
//! because the caller has to add a test after the call.
use super::{
    mutation::changes_container, scope::ScopeBarriers, whole_lines, Candidate, Operation, Returns,
    Split, Subject, Syntax,
};
use ruff_python_ast::statement_visitor::{self, StatementVisitor};
use ruff_python_ast::{helpers::any_over_body, ExceptHandler, Stmt};
use ruff_text_size::{Ranged, TextRange};
use serde::Serialize;

/// The caller gains up to two lines for the test, so a short branch is easier
/// to read where it is.
const FEWEST_LINES: usize = 8;

/// The names that the caller uses to return early.
#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct EarlyResult {
    /// The value to return.
    pub result: String,
    /// Whether to return it. Without this, the result says so itself by not
    /// being None.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub flag: Option<String>,
}

/// One suite of an `if`, and what happens if it does not return.
struct Branch<'a> {
    suite: &'a [Stmt],
    /// The function gives back None right after it.
    is_last: bool,
}

fn cover(suite: &[Stmt]) -> Option<TextRange> {
    Some(suite.first()?.range().cover(suite.last()?.range()))
}

/// Check if nothing but `return None` follows.
fn is_over(rest: &[Stmt], is_last: bool) -> bool {
    match rest {
        [] => is_last,
        [Stmt::Return(last)] => last
            .value
            .as_deref()
            .is_none_or(ruff_python_ast::Expr::is_none_literal_expr),
        _ => false,
    }
}

/// Choose the suite around `range`.
fn inside<'a>(
    suites: impl IntoIterator<Item = &'a [Stmt]>,
    range: TextRange,
) -> Option<&'a [Stmt]> {
    suites
        .into_iter()
        .find(|suite| cover(suite).is_some_and(|all| all.contains_range(range)))
}

fn find(body: &[Stmt], range: TextRange, is_last: bool) -> Option<Branch<'_>> {
    let index = body
        .iter()
        .position(|stmt| stmt.range().contains_range(range))?;
    let is_over = is_over(&body[index + 1..], is_last);
    match &body[index] {
        Stmt::If(branch) => {
            let clauses = branch.elif_else_clauses.iter().map(|c| c.body.as_slice());
            let suites = std::iter::once(branch.body.as_slice()).chain(clauses);
            let suite = inside(suites, range)?;
            if cover(suite)? == range {
                return Some(Branch {
                    suite,
                    is_last: is_over,
                });
            }
            find(suite, range, is_over)
        }
        // What follows here is the next round or the code that cleans up.
        Stmt::For(node) => find(
            inside([node.body.as_slice(), &node.orelse], range)?,
            range,
            false,
        ),
        Stmt::While(node) => find(
            inside([node.body.as_slice(), &node.orelse], range)?,
            range,
            false,
        ),
        Stmt::With(node) => find(&node.body, range, false),
        Stmt::Try(node) => {
            let handlers = node.handlers.iter().map(|handler| {
                let ExceptHandler::ExceptHandler(handler) = handler;
                handler.body.as_slice()
            });
            let suites = [node.body.as_slice(), &node.orelse, &node.finalbody];
            find(
                inside(suites.into_iter().chain(handlers), range)?,
                range,
                false,
            )
        }
        _ => None,
    }
}

/// Count the exits with a value of their own.
#[derive(Default)]
struct Outcomes(usize);

impl<'a> StatementVisitor<'a> for Outcomes {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::Return(exit) => {
                let value = exit.value.as_deref();
                self.0 += usize::from(value.is_some_and(|it| !it.is_none_literal_expr()));
            }
            Stmt::FunctionDef(_) | Stmt::ClassDef(_) => {}
            _ => statement_visitor::walk_stmt(self, stmt),
        }
    }
}

/// Suggest a branch that works out its own values and chooses between results.
pub(super) fn candidate(
    body: &[Stmt],
    syntax: &Syntax,
    barriers: &ScopeBarriers,
    subject: &Subject,
    split: &Split,
    hidden: &[String],
    newlines: &[usize],
) -> Option<Candidate> {
    let branch = find(body, split.range, true)?;
    let mut outcomes = Outcomes::default();
    outcomes.visit_body(branch.suite);
    let (start, end) = whole_lines(subject.source, split.range, newlines)?;
    if outcomes.0 < 2
        || hidden.len() < 2
        || hidden != split.moved
        || split.inputs.is_empty()
        || !split.outputs.is_empty()
        || !split.updated.is_empty()
        || end + 1 - start < FEWEST_LINES
        || any_over_body(branch.suite, changes_container)
        || barriers.excludes(split)
    {
        return None;
    }
    let unused = |name| barriers.find_unused(name, syntax, subject.flow);
    let early_result = (!branch.is_last).then(|| EarlyResult {
        result: unused("result"),
        flag: (split.returns == Returns::WithSignal).then(|| unused("is_done")),
    });
    Some(Candidate {
        range: split.range,
        // The values are safe, but nothing knows what the lines are for.
        is_known: false,
        substantive: Some(split.range),
        size: branch.suite.len(),
        value: 4 * hidden.len() + outcomes.0 - split.inputs.len(),
        op: Operation {
            start,
            end,
            inputs: split.inputs.clone(),
            hidden: hidden.to_vec(),
            returns_or_none: branch.is_last,
            early_result,
            ..Operation::default()
        },
    })
}
