//! Write one function again with a statement at another place.
use super::super::{Module, Operation};
use super::Lines;
use ruff_python_ast::statement_visitor::{self, StatementVisitor};
use ruff_python_ast::{Stmt, StmtFunctionDef};
use ruff_text_size::Ranged;
use std::borrow::Cow;

/// Where the statement goes, next to an original line.
#[derive(Clone, Copy)]
pub(super) enum Place {
    Above(usize),
    Below(usize),
}

/// The lines of a file, each with its original number.
///
/// The bodies of unrelated functions are cut short. The planner only looks at
/// what they are called, and it reads this text once per moved statement.
pub(super) struct Text<'a> {
    lines: Vec<(usize, Cow<'a, str>)>,
    /// The original line with the name of the function.
    name_line: usize,
}

impl<'a> Text<'a> {
    pub(super) fn new(module: &Module<'a>, node: &StmtFunctionDef) -> Self {
        let mut cuts = Cuts {
            module,
            node,
            found: Vec::new(),
        };
        cuts.visit_body(module.body);
        let mut cuts = cuts.found.into_iter().peekable();
        let mut lines = Vec::new();
        for (index, line) in module.source.split_inclusive('\n').enumerate() {
            let number = index + 1;
            while cuts.next_if(|cut| cut.end < number).is_some() {}
            match cuts.peek() {
                Some(cut) if cut.start == number => {
                    let indent = &line[..line.len() - line.trim_start().len()];
                    lines.push((number, Cow::Owned(format!("{indent}..."))));
                }
                Some(cut) if cut.contains(number) => {}
                _ => lines.push((number, Cow::Borrowed(line))),
            }
        }
        Self {
            lines,
            name_line: module.line(node.name.start()),
        }
    }

    /// Move the original lines `moved` to `place`.
    pub(super) fn with_moved(&self, moved: Lines, place: Place) -> Self {
        let (taken, mut lines): (Vec<_>, Vec<_>) = self
            .lines
            .iter()
            .cloned()
            .partition(|(number, _)| moved.contains(*number));
        let at = match place {
            Place::Above(line) => lines.partition_point(|(number, _)| *number < line),
            Place::Below(line) => lines.partition_point(|(number, _)| *number <= line),
        };
        lines.splice(at..at, taken);
        Self {
            lines,
            name_line: self.name_line,
        }
    }

    pub(super) fn join(&self) -> String {
        let mut text = String::new();
        for (_, line) in &self.lines {
            text.push_str(line.trim_end_matches('\n'));
            // The last line of a file can lack one of its own.
            text.push('\n');
        }
        text
    }

    /// Get the line of this text with the name of the function.
    pub(super) fn header(&self) -> usize {
        1 + self
            .lines
            .partition_point(|(number, _)| *number < self.name_line)
    }

    /// Get the original numbers of the lines from `start` to `end`.
    pub(super) fn originals(&self, start: usize, end: usize) -> impl Iterator<Item = usize> + '_ {
        self.lines[start - 1..end].iter().map(|(number, _)| *number)
    }

    /// Give an operation its original line numbers.
    pub(super) fn restore(&self, mut op: Operation, moved: Lines) -> Operation {
        let (mut start, mut end) = (usize::MAX, 0);
        for number in self.originals(op.start, op.end) {
            start = start.min(number);
            end = end.max(number);
        }
        (op.start, op.end) = (start, end);
        op.children = std::mem::take(&mut op.children)
            .into_iter()
            .map(|child| self.restore(child, moved))
            // An inner helper across the gap would need the same instruction.
            .filter(|child| child.end < moved.start || child.start > moved.end)
            .collect();
        op
    }
}

/// Find the bodies of functions that are not around or inside of `node`.
struct Cuts<'a, 'b> {
    module: &'b Module<'a>,
    node: &'b StmtFunctionDef,
    found: Vec<Lines>,
}

impl<'a> StatementVisitor<'a> for Cuts<'_, '_> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if stmt.range() == self.node.range() {
            return;
        }
        if let Stmt::FunctionDef(other) = stmt {
            if !other.range().contains_range(self.node.range()) {
                let first = self.module.lines(&other.body[0]);
                let last = self.module.lines(&other.body[other.body.len() - 1]);
                if let (Some(first), Some(last)) = (first, last) {
                    self.found.push(Lines {
                        start: first.start,
                        end: last.end,
                    });
                }
                return;
            }
        }
        statement_visitor::walk_stmt(self, stmt);
    }
}
