//! Move whole branches out of a function that yields.
//!
//! Each branch is judged by itself. Most of what keeps one in place says
//! nothing about the others. Every condition stays in the caller.
use super::{missing_argument, Candidate, Operation, Returns, ScopeBarriers, Subject, Syntax};
use crate::{
    dataflow::trace,
    functions::skip_docstring,
    splits::planner::{
        evidence::count_lines,
        scope::{Ownership, Scopes},
        terminal_split, whole_lines,
    },
};
use ruff_python_ast::statement_visitor::{self, StatementVisitor};
use ruff_python_ast::{BoolOp, Stmt, StmtFunctionDef, StmtIf};
use ruff_text_size::{Ranged, TextRange, TextSize};
use std::collections::HashSet;

/// A shorter branch is easier to read where it is.
const FEWEST_LINES: usize = 5;

/// A branch with fewer lines than this has to hide `MANY_NAMES`.
const LONG_BRANCH: usize = 8;
const MANY_NAMES: usize = 4;

/// Every suite of every `if`, apart from those in nested functions.
#[derive(Default)]
struct Branches<'a>(Vec<&'a [Stmt]>);

impl<'a> StatementVisitor<'a> for Branches<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::FunctionDef(_) | Stmt::ClassDef(_) => return,
            Stmt::If(node) => {
                self.0.push(&node.body);
                self.0
                    .extend(node.elif_else_clauses.iter().map(|c| c.body.as_slice()));
            }
            _ => {}
        }
        statement_visitor::walk_stmt(self, stmt);
    }
}

/// The range of every loop, apart from those in nested functions.
#[derive(Default)]
struct Loops(Vec<TextRange>);

impl<'a> StatementVisitor<'a> for Loops {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::FunctionDef(_) | Stmt::ClassDef(_) => return,
            Stmt::For(_) | Stmt::While(_) => self.0.push(stmt.range()),
            _ => {}
        }
        statement_visitor::walk_stmt(self, stmt);
    }
}

/// The arguments in `if a is None or b is None:`.
fn missing_arguments(branch: &StmtIf) -> Option<Vec<&str>> {
    let test = branch.test.as_bool_op_expr()?;
    (test.op == BoolOp::Or && branch.elif_else_clauses.is_empty())
        .then(|| test.values.iter().map(missing_argument).collect())?
}

/// What both kinds of branches need.
struct Finder<'a> {
    syntax: &'a Syntax<'a>,
    subject: &'a Subject<'a>,
    barriers: &'a ScopeBarriers<'a>,
    /// The parameters, in the order of the signature.
    parameters: Vec<&'a str>,
    newlines: &'a [usize],
    largest: usize,
}

impl Finder<'_> {
    fn sort(&self, names: &mut [String]) {
        names.sort_by_key(|name| {
            let place = self.parameters.iter().position(|it| it == name);
            place.unwrap_or(usize::MAX)
        });
    }

    fn operation(&self, suite: &[Stmt]) -> Option<Candidate> {
        let split = terminal_split(self.subject, suite)?;
        let (start, end) = whole_lines(self.subject.source, split.range, self.newlines)?;
        let lines = end + 1 - start;
        let hidden: Vec<_> = split
            .moved
            .iter()
            .filter(|name| !self.parameters.contains(&name.as_str()))
            .cloned()
            .collect();
        let holds = |at: &TextRange| split.range.contains_range(*at);
        if !split.unset.is_empty()
            || split.awaits
            || split.returns != Returns::Never
            || split.inputs.is_empty()
            || split.inputs.len() > 3
            || hidden.len() < 2
            || !(FEWEST_LINES..=self.largest).contains(&lines)
            || self.syntax.recursive.iter().any(holds)
            || self.syntax.counts_callers.iter().any(holds)
            || self.barriers.excludes_except(&split, Ownership::Branch)
        {
            return None;
        }
        let mut inputs = split.inputs.clone();
        let mut outputs = split.outputs.clone();
        self.sort(&mut inputs);
        self.sort(&mut outputs);
        Some(Candidate {
            range: split.range,
            // The values are safe, but nothing knows what the lines are for.
            is_known: false,
            substantive: Some(split.range),
            size: suite.len(),
            value: 4 * hidden.len() + lines - inputs.len(),
            op: Operation {
                start,
                end,
                inputs,
                outputs,
                hidden,
                ..Operation::default()
            },
        })
    }

    /// Fill in the arguments that the caller left out.
    fn defaults(&self, branch: &StmtIf) -> Option<Candidate> {
        let names: HashSet<_> = missing_arguments(branch)?.into_iter().collect();
        let mut found = self.operation(&branch.body)?;
        // The test and the results together say what the lines are for.
        found.is_known = true;
        let outputs: HashSet<_> = found.op.outputs.iter().map(String::as_str).collect();
        (outputs == names
            && names.len() > 1
            && names
                .iter()
                .all(|name| found.op.inputs.iter().any(|it| it == name)))
        .then_some(found)
    }

    /// Give out every value of a branch with `yield from`.
    fn stream(&self, suite: &[Stmt]) -> Option<Candidate> {
        let mut loops = Loops::default();
        loops.visit_body(suite);
        let in_loop = |at: &TextSize| loops.0.iter().any(|it| it.contains(*at));
        if !self.syntax.yields.iter().any(in_loop) {
            return None;
        }
        let mut found = self.operation(suite)?;
        found.op.yield_from = true;
        let is_long = found.op.end + 1 - found.op.start >= LONG_BRANCH;
        (found.op.outputs.is_empty() && (is_long || found.op.hidden.len() >= MANY_NAMES))
            .then_some(found)
    }
}

pub(in crate::splits::planner) fn find(
    function: &StmtFunctionDef,
    syntax: &Syntax,
    scopes: &Scopes,
    source: &str,
    newlines: &[usize],
) -> Vec<Candidate> {
    let flow = trace(function);
    // Only a whole branch can trade its yields for a `yield from`. Nothing
    // else may use this trace.
    let mut delegated = trace(function);
    delegated
        .anchors
        .retain(|anchor| !syntax.yields.contains(&anchor.offset));
    let body = skip_docstring(&function.body);
    let finder = |subject, barriers| Finder {
        syntax,
        subject,
        barriers,
        parameters: function
            .parameters
            .iter()
            .map(|it| it.name().as_str())
            .collect(),
        newlines,
        largest: count_lines(source, &flow) * 3 / 4,
    };

    let mut found = Vec::new();
    let subject = Subject::new(source, &flow);
    let barriers = scopes.barriers(function, &flow, syntax);
    let defaults = finder(&subject, &barriers);
    found.extend(
        body.iter()
            .filter_map(Stmt::as_if_stmt)
            .filter_map(|branch| defaults.defaults(branch)),
    );

    // An async function cannot use `yield from`.
    if !function.is_async {
        let subject = Subject::new(source, &delegated);
        let barriers = scopes.barriers(function, &delegated, syntax);
        let streams = finder(&subject, &barriers);
        let mut branches = Branches::default();
        branches.visit_body(body);
        found.extend(branches.0.iter().filter_map(|suite| streams.stream(suite)));
    }
    found
}
