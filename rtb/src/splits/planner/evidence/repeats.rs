//! Find operations that a function spells out more than once.
//!
//! Copies that a helper could replace differ in their local names, in constants
//! and in which attribute of a local they start from. They call the same
//! functions and methods in the same order.
use super::{own_names, Candidate, Dataflow, TextRange};
use ruff_python_ast::token::{Token, TokenKind};
use ruff_text_size::Ranged;
use std::collections::HashMap;

/// A few similar lines are easier to read than a call.
const FEWEST_LINES: usize = 9;

/// The words of a function, with the parts that copies may change left out.
pub(super) struct Words<'a>(Vec<(TextRange, &'a str)>);

impl<'a> Words<'a> {
    pub fn new(source: &'a str, tokens: &[Token], flow: &Dataflow) -> Self {
        let locals = own_names(flow);
        let mut words: Vec<(TextRange, &str)> = Vec::new();
        for (at, token) in tokens.iter().enumerate() {
            let is_called = tokens
                .get(at + 1)
                .is_some_and(|next| next.kind() == TokenKind::Lpar);
            let text = &source[token.range()];
            let word = match token.kind() {
                TokenKind::Comment | TokenKind::NonLogicalNewline => continue,
                TokenKind::Newline | TokenKind::Indent | TokenKind::Dedent => "\n",
                TokenKind::Name => match words.as_slice() {
                    [.., (_, "<local>"), (_, ".")] if !is_called => "<attribute>",
                    [.., (_, ".")] => text,
                    _ if locals.contains(text) => "<local>",
                    _ => text,
                },
                TokenKind::Int | TokenKind::Float | TokenKind::String => "<constant>",
                _ => text,
            };
            words.push((token.range(), word));
        }
        Self(words)
    }

    fn within(&self, range: TextRange) -> Vec<&'a str> {
        let start = self.0.partition_point(|(at, _)| at.start() < range.start());
        self.0[start..]
            .iter()
            .take_while(|(at, _)| at.end() <= range.end())
            .map(|(_, word)| *word)
            // The end of the block before can touch the first word.
            .skip_while(|word| *word == "\n")
            .collect()
    }

    /// Mark each complete range that has a copy elsewhere in the function.
    pub fn mark_copies(&self, pool: &mut [Candidate]) {
        let mut same: HashMap<_, Vec<usize>> = HashMap::new();
        for (at, c) in pool.iter().enumerate() {
            if c.is_complete && c.op.end - c.op.start + 1 >= FEWEST_LINES {
                same.entry(self.within(c.range)).or_default().push(at);
            }
        }
        for group in same.values() {
            let copies = group.iter().filter(|&&at| {
                group
                    .iter()
                    .any(|&other| pool[at].range.intersect(pool[other].range).is_none())
            });
            for at in copies.copied().collect::<Vec<_>>() {
                pool[at].copies = Some(group[0]);
            }
        }
    }
}

/// Copies are cut the same way, so each is worth what they are worth together.
pub(super) fn share_value(pool: &mut [Candidate]) {
    let mut totals: HashMap<usize, (f64, f64)> = HashMap::new();
    for c in pool.iter() {
        if let Some(copies) = c.copies {
            let (sum, count) = totals.entry(copies).or_default();
            *sum += c.value;
            *count += 1.0;
        }
    }
    for c in pool {
        if let Some((sum, count)) = c.copies.and_then(|copies| totals.get(&copies)) {
            c.value = sum / count;
        }
    }
}
