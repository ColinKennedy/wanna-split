//! Describe scores to a person or to another program.

use std::collections::BTreeSet;
use std::fmt::Write as _;
use std::path::{Path, PathBuf};

use ruff_text_size::{TextRange, TextSize};
use serde::Serialize;

use crate::codes::{self, Code};
use crate::score::{Score, Verdict};
use crate::splits::{Returns, Split, CAREFUL_CONFIDENCE, CLEAN_CONFIDENCE};

const LINE_WIDTH: usize = 80;

/// A score, described with line numbers instead of offsets.
#[derive(Debug, Serialize)]
pub struct Entry {
    /// Which finding this is, such as `RTB101`. It is empty within the limits.
    pub code: Option<&'static str>,
    /// The file that contains the function.
    pub path: PathBuf,
    /// The function's dotted name.
    pub name: String,
    /// The function's first line.
    pub first_line: usize,
    /// The function's last line.
    pub last_line: usize,
    /// The estimated reading time.
    pub seconds: f64,
    /// How many words a person would say.
    pub words: usize,
    /// How many of those words only pass a value along to a call.
    pub argument_words: usize,
    /// `fine`, `soft` or `hard`.
    pub verdict: &'static str,
    /// What a person would say.
    pub spoken: String,
    /// The recommended places to split.
    pub splits: Vec<SplitEntry>,
}

/// A recommended split, described with line numbers instead of offsets.
#[derive(Debug, Serialize)]
pub struct SplitEntry {
    /// Which finding this is, such as `RTB201`.
    pub code: &'static str,
    /// The first line to move.
    pub first_line: usize,
    /// The last line to move.
    pub last_line: usize,
    /// How cleanly the variables separate, from 0 to 1.
    pub confidence: f64,
    /// What the confidence means: `clean`, `shares variables` or `tangled`.
    pub separation: &'static str,
    /// How many words leave the original function.
    pub words_saved: usize,
    /// The local variables that the new function needs.
    pub inputs: Vec<String>,
    /// The local variables that the original function needs back.
    pub outputs: Vec<String>,
    /// The variables that go in, get changed, and must come back out.
    pub updated: Vec<String>,
    /// The inputs and outputs that have no value on some paths.
    pub unset: Vec<String>,
    /// The local variables that would leave the original function.
    pub moved: Vec<String>,
    /// Whether any path returns from the original function.
    pub returns: bool,
    /// Whether any path raises an error on purpose.
    pub raises: bool,
    /// Whether the new function must be `async`, and its call awaited.
    pub awaits: bool,
    /// What to do after the call because of a `return`.
    pub caller_must: Option<&'static str>,
}

/// Get the finding about the function's own reading time.
fn find_code(verdict: Verdict) -> Option<Code> {
    match verdict {
        Verdict::Fine => None,
        Verdict::Soft => Some(Code::OverSoftLimit),
        Verdict::Hard => Some(Code::OverHardLimit),
    }
}

/// Describe `score` using the lines of `source`.
#[must_use]
pub fn describe(path: &Path, source: &str, score: &Score) -> Entry {
    let (first_line, last_line) = find_lines(source, score.range);

    Entry {
        code: find_code(score.verdict).map(Code::name),
        path: path.to_path_buf(),
        name: score.name.clone(),
        first_line,
        last_line,
        seconds: round(score.seconds),
        words: score.words.len(),
        argument_words: score.argument_words,
        verdict: match score.verdict {
            Verdict::Fine => "fine",
            Verdict::Soft => "soft",
            Verdict::Hard => "hard",
        },
        spoken: score.words.join(" "),
        splits: score
            .splits
            .iter()
            .map(|split| describe_split(source, split))
            .collect(),
    }
}

/// Write `entry` as text, with everything a person would say if `is_reading`.
///
/// Every finding starts with a line such as `file.py:12: RTB201 ...`, like the
/// output of most linters, and anything about it is indented below.
#[must_use]
pub fn to_text(entry: &Entry, is_reading: bool) -> String {
    let code = entry
        .code
        .map(|code| format!("{code} "))
        .unwrap_or_default();
    let limit = match entry.verdict {
        "fine" => "within the limits".to_string(),
        verdict => format!("over the {verdict} limit"),
    };
    let mut text = format!(
        "{}:{}: {code}{} (lines {}-{}) takes {:.1}s to read, {limit} \
         ({} words, {} in plain arguments)\n",
        entry.path.display(),
        entry.first_line,
        entry.name,
        entry.first_line,
        entry.last_line,
        entry.seconds,
        entry.words,
        entry.argument_words,
    );

    if is_reading {
        let _ = writeln!(text, "    \"{}\"", entry.spoken);
    }

    for split in &entry.splits {
        let _ = write!(
            text,
            "{}:{}: {}",
            entry.path.display(),
            split.first_line,
            split_to_text(split)
        );
    }

    text
}

/// Document every code in `entries`, and the labels that their reports use.
///
/// The result is empty if there is nothing to explain.
#[must_use]
pub fn explain(entries: &[Entry]) -> Option<String> {
    let reported: BTreeSet<_> = entries
        .iter()
        .flat_map(|entry| {
            let splits = entry.splits.iter().map(|split| split.code);

            entry.code.into_iter().chain(splits)
        })
        .collect();

    if reported.is_empty() {
        return None;
    }

    let mut text = "What the codes mean\n".to_string();

    for code in Code::ALL {
        if reported.contains(code.name()) {
            let _ = write!(text, "\n{}", code.explain());
        }
    }

    let labels = explain_labels(entries);

    if !labels.is_empty() {
        text.push_str("\nWhat the labels mean\n\n");

        for (label, meaning) in labels {
            let _ = writeln!(text, "{label}: {meaning}");
        }
    }

    Some(text.lines().map(wrap).collect())
}

fn explain_labels(entries: &[Entry]) -> Vec<(&'static str, String)> {
    let splits: Vec<_> = entries.iter().flat_map(|entry| &entry.splits).collect();
    let is_used = |has: fn(&SplitEntry) -> bool| splits.iter().any(|split| has(split));
    let labels = [
        (is_used(|_| true), CONFIDENCE, codes::explain_confidence()),
        (
            is_used(|_| true),
            NEEDS,
            "The local variables to pass to the new function. Names from outside of the \
             function, and `self` or `cls`, are not listed."
                .to_string(),
        ),
        (
            is_used(|split| gives_back(split).is_some()),
            GIVES_BACK,
            "The variables that later code still reads. Return these from the new function \
             and assign them where it is called."
                .to_string(),
        ),
        (
            is_used(|split| !split.updated.is_empty()),
            UPDATED,
            "Goes in, is modified or replaced, and is used again later. Changing an object \
             in place still works after the move, but giving a variable a new value only \
             works if the caller assigns the result. Check for both."
                .to_string(),
        ),
        (
            is_used(|split| !split.unset.is_empty()),
            UNSET,
            "Has no value on some paths, so passing or returning it can fail where the \
             original did not. Give it a value on every path first."
                .to_string(),
        ),
        (
            is_used(|split| !split.moved.is_empty()),
            MOVED,
            "The variables that leave the original function. Create them inside the new \
             function, and do not pass them in or return them. Move every line that gives \
             them a value, including their starting values."
                .to_string(),
        ),
        (
            is_used(|split| split.raises),
            RAISES,
            "Some path raises an error on purpose. It passes through the call as it did \
             before, so do not catch it or turn it into a return value."
                .to_string(),
        ),
        (
            is_used(|split| split.awaits),
            AWAITS,
            "The lines use `await`, `async for` or `async with`. Without `await` in front \
             of its call, the new function never runs."
                .to_string(),
        ),
        (
            is_used(|split| split.caller_must.is_some()),
            CALLER_MUST,
            "What to write after the call so that a `return` in the moved lines still \
             leaves the original function. Skipping it changes what the code does."
                .to_string(),
        ),
    ];

    labels
        .into_iter()
        .filter(|(is_used, ..)| *is_used)
        .map(|(_, label, meaning)| (label, meaning))
        .collect()
}

/// Break a line so that it fits, with later parts indented under the first one.
fn wrap(line: &str) -> String {
    let indent = " ".repeat(line.len() - line.trim_start().len());
    let mut text = indent.clone();
    let mut width = indent.len();

    for (index, word) in line.split_whitespace().enumerate() {
        if index > 0 && width + 1 + word.len() > LINE_WIDTH {
            let _ = write!(text, "\n{indent}  ");
            width = indent.len() + 2;
        } else if index > 0 {
            text.push(' ');
            width += 1;
        }

        text.push_str(word);
        width += word.len();
    }

    text.push('\n');

    text
}

const CONFIDENCE: &str = "confidence";
const NEEDS: &str = "needs";
const GIVES_BACK: &str = "gives back";
const UPDATED: &str = "changes a shared value";
const UNSET: &str = "might have no value";
const MOVED: &str = "moves away with it";
const RAISES: &str = "raises";
const AWAITS: &str = "awaits";
const CALLER_MUST: &str = "caller must";

fn describe_split(source: &str, split: &Split) -> SplitEntry {
    let (first_line, last_line) = find_lines(source, split.range);

    SplitEntry {
        code: split.code.name(),
        first_line,
        last_line,
        confidence: round(split.confidence),
        separation: describe_separation(split.confidence),
        words_saved: split.words_saved,
        inputs: split.inputs.clone(),
        outputs: split.outputs.clone(),
        updated: split.updated.clone(),
        unset: split.unset.clone(),
        moved: split.moved.clone(),
        returns: split.returns != Returns::Never,
        raises: split.raises,
        awaits: split.awaits,
        caller_must: split.code.caller_must(),
    }
}

fn describe_separation(confidence: f64) -> &'static str {
    if confidence >= CLEAN_CONFIDENCE {
        "clean"
    } else if confidence >= CAREFUL_CONFIDENCE {
        "shares variables"
    } else {
        "tangled"
    }
}

/// Get the values to assign after the call. `return` has its own instructions.
fn gives_back(split: &SplitEntry) -> Option<String> {
    if split.outputs.is_empty() && split.returns {
        None
    } else {
        Some(list(&split.outputs))
    }
}

fn split_to_text(split: &SplitEntry) -> String {
    let mut text = format!(
        "{} lines {}-{} could be a new function (confidence {:.2}, {})\n",
        split.code, split.first_line, split.last_line, split.confidence, split.separation,
    );
    let optional = |names: &[String]| (!names.is_empty()).then(|| list(names));
    let raises = "an error passes through the call, do not catch it";
    let awaits = "make the new function async and await its call";
    let details = [
        (NEEDS, Some(list(&split.inputs))),
        (GIVES_BACK, gives_back(split)),
        (UPDATED, optional(&split.updated)),
        (UNSET, optional(&split.unset)),
        (MOVED, optional(&split.moved)),
        (RAISES, split.raises.then(|| raises.to_string())),
        (AWAITS, split.awaits.then(|| awaits.to_string())),
        (CALLER_MUST, split.caller_must.map(String::from)),
    ];

    for (label, detail) in details {
        if let Some(detail) = detail {
            let _ = writeln!(text, "    {label}: {detail}");
        }
    }

    text
}

fn list(names: &[String]) -> String {
    if names.is_empty() {
        "nothing".to_string()
    } else {
        names.join(", ")
    }
}

fn find_lines(source: &str, range: TextRange) -> (usize, usize) {
    (
        find_line(source, range.start()),
        find_line(source, range.end()),
    )
}

fn find_line(source: &str, offset: TextSize) -> usize {
    source[..offset.to_usize()].matches('\n').count() + 1
}

fn round(value: f64) -> f64 {
    (value * 100.0).round() / 100.0
}
