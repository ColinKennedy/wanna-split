//! Recommend which parts of a function could become functions of their own.

use std::rc::Rc;

use ruff_text_size::{TextRange, TextSize};

use crate::codes::Code;
use crate::dataflow::{Block, Dataflow, Statement};
use crate::graph::{
    find_needed, find_rewritten, follow, Event, Known, NameSet, Route, Step, Value,
};
use crate::speech::SpokenWord;

/// Reading a call to the new function costs about this much, besides its values.
const CALL_WORDS: usize = 3;
/// The caller also has to read "result", "if result is not none" and "return result".
const EARLY_RETURN_WORDS: usize = 8;
/// A split which saves the reader less than this is not worth making.
const MINIMUM_WORDS_SAVED: usize = 8;
/// Every new function is one more name to learn, so a small split must earn it.
const SPLIT_COST: f64 = 2.0;
/// At or above this, only a few values cross between the two functions.
pub const CLEAN_CONFIDENCE: f64 = 0.75;
/// Below this, too many values cross between the two functions to move code safely.
pub const CAREFUL_CONFIDENCE: f64 = 0.5;
/// Below this, there is no separation to speak of.
const MINIMUM_CONFIDENCE: f64 = 0.3;
/// A variable that might not have a value yet always needs a closer look.
const UNSET_CONFIDENCE: f64 = 0.7;
/// Telling the caller whether to stop is a second result, and an easy one to get wrong.
const SIGNAL_PENALTY: f64 = 0.35;
/// Moving more of the function than this mostly moves the problem.
const LARGE_SHARE: f64 = 0.65;
/// Moving more of the function than this leaves little more than a wrapper behind.
const LARGEST_SHARE: f64 = 0.75;
/// Moving this many variables away is enough for the full reward.
const FULL_REWARD: usize = 3;

/// What the original function has to do with a `return` that moves away.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Returns {
    /// There is no `return` to think about.
    Never,
    /// Nothing runs afterwards, so the new function's result is the function's own.
    Always,
    /// Some paths return something that is never `None`, so `None` can mean "carry on".
    IfNotNone,
    /// Some paths return something that could be `None`, so the caller needs a signal.
    WithSignal,
}

/// Part of a function which could become its own function.
#[derive(Debug, Clone)]
pub struct Split {
    /// The statements to move.
    pub range: TextRange,
    /// What kind of recommendation this is.
    pub code: Code,
    /// How cleanly the variables separate, from 0 to 1. It is not a probability.
    pub confidence: f64,
    /// The words that the reader no longer needs to read in the original function.
    pub words_saved: usize,
    /// The values that the new function needs.
    pub inputs: Vec<String>,
    /// The values that the original function needs back.
    pub outputs: Vec<String>,
    /// The inputs which get changed here and are used again afterwards.
    pub updated: Vec<String>,
    /// The inputs and outputs that do not have a value on some paths.
    pub unset: Vec<String>,
    /// The variables that move away, so that the original function is rid of them.
    pub moved: Vec<String>,
    /// What to do with the new function's result.
    pub returns: Returns,
    /// Whether some path ends with a `raise`.
    pub raises: bool,
    /// Whether the new function has to be `async`.
    pub awaits: bool,
    has_little_benefit: bool,
}

/// Find the best parts to split out of a function, in source code order.
///
/// Recommendations never overlap one another.
#[must_use]
pub fn recommend(source: &str, flow: &Dataflow, spoken: &[SpokenWord]) -> Vec<Split> {
    let subject = Subject::new(source, flow, spoken);
    let candidates = flow
        .blocks
        .iter()
        .flat_map(|block| subject.find_candidates(block))
        .filter(|split| split.confidence >= MINIMUM_CONFIDENCE)
        .collect();

    choose_best_together(candidates)
}

/// Choose the splits which are worth the most in total, without any overlaps.
///
/// Taking the single best split first would favor one large split over several
/// smaller ones that each hold one idea.
fn choose_best_together(mut candidates: Vec<Split>) -> Vec<Split> {
    candidates.sort_by_key(|split| split.range.end());

    // `best[count]` is the most that the first `count` candidates can be worth.
    let mut best = vec![0.0];

    for (index, split) in candidates.iter().enumerate() {
        let with_split = worth(split) + best[count_before(&candidates, split)];
        best.push(with_split.max(best[index]));
    }

    let mut chosen = Vec::new();
    let mut count = candidates.len();

    while count > 0 {
        if best[count] > best[count - 1] {
            let split = &candidates[count - 1];
            chosen.push(split.clone());
            count = count_before(&candidates, split);
        } else {
            count -= 1;
        }
    }

    chosen.reverse();

    chosen
}

/// Count the candidates that end before `split` starts. They must be in order.
fn count_before(candidates: &[Split], split: &Split) -> usize {
    candidates.partition_point(|other| other.range.end() <= split.range.start())
}

/// Prefer confident splits first and then larger ones.
#[allow(clippy::cast_precision_loss)]
fn worth(split: &Split) -> f64 {
    let benefit = if split.has_little_benefit { 0.5 } else { 1.0 };

    benefit * split.confidence.powi(2) * (split.words_saved as f64).sqrt() - SPLIT_COST
}

/// A function and everything that is known about it.
struct Subject<'a> {
    planning: bool,
    /// A verified group of bare exits and a final binding can return an
    /// explicit success flag alongside that value in an outline.
    guarded_result: Option<TextRange>,
    source: &'a str,
    flow: &'a Dataflow,
    spoken: &'a [SpokenWord],
    /// What is known before each step. It is empty for steps that never run.
    known: Vec<Option<Rc<Known>>>,
    /// The variables whose value may still be read, before each step.
    needed: Vec<NameSet>,
    /// The variables that may still be given a value, from each step onward.
    rewritten: Vec<NameSet>,
    /// Every variable, for finding the ones that are missing somewhere.
    everything: NameSet,
}

impl<'a> Subject<'a> {
    fn new(source: &'a str, flow: &'a Dataflow, spoken: &'a [SpokenWord]) -> Self {
        let start = Known {
            maybe_written: flow.parameters.clone(),
            written: flow.parameters.clone(),
            ..Known::default()
        };

        Self {
            planning: false,
            guarded_result: None,
            source,
            flow,
            spoken,
            known: follow(&flow.steps, &(0..flow.steps.len()), start),
            needed: find_needed(&flow.steps),
            rewritten: find_rewritten(&flow.steps),
            everything: (0..flow.names.len()).collect(),
        }
    }

    fn find_candidates(&self, block: &Block) -> Vec<Split> {
        let uses: Vec<_> = block
            .statements
            .iter()
            .map(|statement| Uses::new(self.flow, statement))
            .collect();

        (0..uses.len())
            .flat_map(|first| self.find_candidates_from(&block.statements[first..], &uses[first..]))
            .collect()
    }

    /// Try every run that starts with the first of `statements`.
    fn find_candidates_from(&self, statements: &[Statement], uses: &[Uses]) -> Vec<Split> {
        // Earlier statements never depend on later ones, so one pass is enough
        // for every run that starts here.
        let traces: Vec<_> = statements[0]
            .steps
            .iter()
            .enumerate()
            .filter(|(_, steps)| self.known[steps.start].is_some())
            .map(|(copy, steps)| {
                let end = statements[statements.len() - 1].steps[copy].end;
                let known = follow(&self.flow.steps, &(steps.start..end), Known::default());

                Trace {
                    copy,
                    start: steps.start,
                    known,
                }
            })
            .collect();

        if traces.is_empty() {
            return Vec::new();
        }

        (1..=statements.len())
            .filter_map(|count| {
                Run {
                    subject: self,
                    statements: &statements[..count],
                    uses: &uses[..count],
                    range: statements[0].range.cover(statements[count - 1].range),
                }
                .to_split(&traces)
            })
            .collect()
    }

    fn to_strings(&self, names: &NameSet) -> Vec<String> {
        let mut names: Vec<_> = names
            .iter()
            .map(|name| self.flow.names[name].clone())
            .collect();
        names.sort();

        names
    }

    fn count_words(&self, range: TextRange) -> usize {
        let start = |word: &SpokenWord| word.range.start() < range.start();
        let end = |word: &SpokenWord| word.range.end() <= range.end();

        self.spoken.partition_point(end) - self.spoken.partition_point(start)
    }
}

/// How one statement uses variables, no matter which paths run.
#[derive(Default)]
struct Uses {
    written: NameSet,
    changed: NameSet,
    /// Everything that is read, written or changed.
    touched: NameSet,
    /// Left without a value by `del` or at the end of `except ... as`.
    deleted: NameSet,
    /// Left without a value at the end of `except ... as`, but not by `del`.
    expired: NameSet,
    raises: bool,
    returns: bool,
    awaits: bool,
}

impl Uses {
    fn new(flow: &Dataflow, statement: &Statement) -> Self {
        let mut uses = Self::default();

        for step in &flow.steps[statement.steps[0].clone()] {
            match step.event {
                Event::Read(name) => uses.touched.insert(name),
                Event::Write(name) => {
                    uses.written.insert(name);
                    uses.touched.insert(name);
                }
                Event::Change(name) => {
                    uses.changed.insert(name);
                    uses.touched.insert(name);
                }
                Event::Return(_) => uses.returns = true,
                Event::Raise => uses.raises = true,
                // Leaving an exception handler clears its target, even if
                // that name previously held a value the caller still reads.
                Event::Delete(name) => uses.deleted.insert(name),
                Event::Expire(name) => {
                    uses.deleted.insert(name);
                    uses.expired.insert(name);
                }
                Event::Await => uses.awaits = true,
                Event::Nothing | Event::NotNone(_) | Event::Capture(_) => {}
            }
        }

        uses
    }
}

/// What is known within a block, if only the code since `start` is considered.
struct Trace {
    /// Which of the block's copies this is about. See `Statement::steps`.
    copy: usize,
    start: usize,
    known: Vec<Option<Rc<Known>>>,
}

/// Everything that crosses between a run and the code around it.
#[derive(Default)]
struct Crossing {
    /// Read before the run is certain to have written it.
    read: NameSet,
    /// Written by the run and needed by the code after it.
    outputs: NameSet,
    /// Needed by the code after it, but not always written by the run.
    kept: NameSet,
    /// Needed by the code after it, no matter who wrote it.
    needed: NameSet,
    /// Might have a value when the run starts.
    maybe_ready: NameSet,
    /// Has no value on some of the paths to the run.
    unready: NameSet,
    /// Written, and then needed by code that an error or a `return` leads to.
    lost: NameSet,
    /// Needed by code that an error or a `return` leads to, no matter who wrote it.
    needed_early: NameSet,
    /// Used by a nested function from before the run.
    captured_before: NameSet,
    /// Used by a nested function from the run, and given another value later.
    changed_after_capture: NameSet,
    /// Whether any path reaches the code after the run.
    continues: bool,
    /// Whether any path leaves the function with a `return`.
    returns: bool,
    /// Whether any `return` could give back `None`.
    returns_none: bool,
}

/// Neighboring statements which might be moved together.
struct Run<'a> {
    subject: &'a Subject<'a>,
    statements: &'a [Statement],
    uses: &'a [Uses],
    range: TextRange,
}

impl Run<'_> {
    /// Check that no statement needs to leave the code around this run.
    fn can_move(&self) -> bool {
        let flow = self.subject.flow;
        let shares = |uses: &Uses| !uses.written.and(&flow.shared).is_empty();

        !self.uses.iter().any(shares)
            && flow
                .anchors
                .iter()
                .filter(|anchor| self.range.contains(anchor.offset))
                .all(|anchor| {
                    anchor
                        .target
                        .is_some_and(|target| self.range.contains_range(target))
                })
    }

    fn to_split(&self, traces: &[Trace]) -> Option<Split> {
        let words = self.subject.count_words(self.range);

        let share = share(words, self.subject.spoken.len());

        if (!self.subject.planning
            && (words < CALL_WORDS + MINIMUM_WORDS_SAVED || share > LARGEST_SHARE))
            || !self.can_move()
        {
            return None;
        }

        let crossing = self.find_crossing(traces);

        if self.is_torn(&crossing) {
            return None;
        }

        let returns = crossing.find_returns().or_else(|| {
            (self.subject.guarded_result == Some(self.range)
                && crossing.returns_none
                && crossing.outputs.iter().count() == 1)
                .then_some(Returns::WithSignal)
        })?;
        let outputs = &crossing.outputs;
        // If this may leave an output unwritten then its old value is needed.
        let mut inputs = crossing.read.clone();
        inputs.extend(&crossing.kept.and(outputs));
        let written = self.join(|uses| &uses.written);
        // A definitely unbound local cannot be passed. Its binding must move
        // with the read, or the helper would look it up as a global instead.
        if self.subject.planning
            && !crossing
                .read
                .without(&crossing.maybe_ready)
                .without(&written)
                .is_empty()
        {
            return None;
        }
        let mut inputs = inputs.and(&crossing.maybe_ready);
        let unset = Self::find_unset(&crossing, &inputs);

        for name in inputs.clone().iter() {
            if !self.subject.planning
                && matches!(self.subject.flow.names[name].as_str(), "self" | "cls")
            {
                inputs.remove(name);
            }
        }

        let mut caller_words = CALL_WORDS + inputs.iter().count() + outputs.iter().count();

        if matches!(returns, Returns::IfNotNone | Returns::WithSignal) {
            caller_words += EARLY_RETURN_WORDS;
        }

        let words_saved = words.saturating_sub(caller_words);

        if !self.subject.planning && words_saved < MINIMUM_WORDS_SAVED {
            return None;
        }

        // An input that changes, or is replaced, is shared with the code after it.
        let mut updated = self.join(|uses| &uses.changed).and(&crossing.needed);
        updated.extend(outputs);
        let updated = updated.and(&inputs);
        // The caller still mentions an input, even if it gets another value here.
        let moved = written.without(outputs).without(&inputs);
        if self.subject.planning && self.leaves_unbound_read(&moved, traces) {
            return None;
        }
        let confidence = self.rate(&inputs, outputs, &updated, &unset, &moved, returns);

        Some(Split {
            range: self.range,
            code: self.choose_code(&crossing, &updated, returns, confidence),
            confidence,
            words_saved,
            inputs: self.subject.to_strings(&inputs),
            outputs: self.subject.to_strings(outputs),
            updated: self.subject.to_strings(&updated),
            unset: self.subject.to_strings(&unset),
            moved: self.subject.to_strings(&moved),
            returns,
            raises: self.uses.iter().any(|uses| uses.raises),
            awaits: self.uses.iter().any(|uses| uses.awaits),
            has_little_benefit: self.has_little_benefit(share),
        })
    }

    /// A later assignment makes an earlier read local even on a path that
    /// never reaches the assignment. Moving both together is safe. Leaving
    /// the read in the caller could turn it into a global lookup.
    fn leaves_unbound_read(&self, moved: &NameSet, traces: &[Trace]) -> bool {
        let subject = self.subject;
        let unbound = moved
            .and(&subject.needed[0])
            .without(&subject.flow.parameters);
        if unbound.is_empty() {
            return false;
        }
        let last = self.statements.last().unwrap();
        subject.flow.steps.iter().enumerate().any(|(index, step)| {
            let Event::Read(name) = step.event else {
                return false;
            };
            unbound.contains(name)
                && subject.known[index]
                    .as_ref()
                    .is_some_and(|before| !before.written.contains(name))
                && !traces
                    .iter()
                    .any(|trace| (trace.start..last.steps[trace.copy].end).contains(&index))
        })
    }

    /// Check if both sides would have their own copy of what must be one variable.
    fn is_torn(&self, crossing: &Crossing) -> bool {
        let written = self.join(|uses| &uses.written);

        self.misses_update(crossing)
            || !crossing.changed_after_capture.is_empty()
            || !written.and(&crossing.captured_before).is_empty()
            || self.is_entangled()
    }

    /// Check if the code around this run would miss what happened to a name.
    ///
    /// Both sides hold the same object, so changing it in place needs nothing
    /// back. A name that gets another value, even by `+=`, is an output and its
    /// old value is an input wherever a path keeps it. Neither works if an error
    /// leads to code that reads the new value, because a function that raises
    /// gives nothing back, or if the name has no value once the run is over.
    fn misses_update(&self, crossing: &Crossing) -> bool {
        let unbound = self.join(|uses| &uses.deleted);

        !crossing.lost.is_empty()
            || !unbound.and(&crossing.needed).is_empty()
            || !unbound.and(&crossing.needed_early).is_empty()
    }

    /// Check if a nested function changes a variable that is used on both sides.
    fn is_entangled(&self) -> bool {
        let flow = self.subject.flow;

        flow.entangled.iter().any(|name| {
            let is_used = |step: &Step| match &step.event {
                Event::Read(other) | Event::Write(other) | Event::Change(other) => *other == name,
                Event::Capture(names) => names.contains(name),
                _ => false,
            };
            let count = |steps: &[Step]| steps.iter().filter(|step| is_used(step)).count();
            let inside: usize = self
                .statements
                .iter()
                .flat_map(|statement| &statement.steps)
                .map(|steps| count(&flow.steps[steps.clone()]))
                .sum();

            inside > 0 && (inside < count(&flow.steps) || flow.parameters.contains(name))
        })
    }

    fn choose_code(
        &self,
        crossing: &Crossing,
        updated: &NameSet,
        returns: Returns,
        confidence: f64,
    ) -> Code {
        let only_checks = crossing.outputs.is_empty()
            && updated.is_empty()
            && (0..self.uses.len())
                .all(|index| self.uses[index].raises && self.is_guard(index, &crossing.outputs));

        match returns {
            Returns::Always => Code::ReturnsAlways,
            Returns::IfNotNone => Code::ReturnsEarly,
            Returns::WithSignal => Code::ReturnsEarlyWithSignal,
            Returns::Never if only_checks => Code::OnlyChecks,
            Returns::Never if confidence >= CLEAN_CONFIDENCE => Code::Clean,
            Returns::Never if confidence >= CAREFUL_CONFIDENCE => Code::SharesVariables,
            Returns::Never => Code::Tangled,
        }
    }

    fn join(&self, choose: impl Fn(&Uses) -> &NameSet) -> NameSet {
        let mut names = NameSet::default();
        self.uses.iter().for_each(|uses| names.extend(choose(uses)));

        names
    }

    fn find_crossing(&self, traces: &[Trace]) -> Crossing {
        let last = &self.statements[self.statements.len() - 1];
        let mut crossing = Crossing::default();

        for trace in traces {
            crossing.add(self.subject, trace, last.steps[trace.copy].end);
        }

        crossing
    }

    /// Get the variables that cannot be passed, or given back, on some paths.
    fn find_unset(crossing: &Crossing, inputs: &NameSet) -> NameSet {
        let mut names = inputs.clone();
        names.extend(&crossing.kept.and(&crossing.outputs));

        names.and(&crossing.unready)
    }

    /// Rate how cleanly the variables here separate from the code around them.
    #[allow(clippy::cast_precision_loss)]
    fn rate(
        &self,
        inputs: &NameSet,
        outputs: &NameSet,
        updated: &NameSet,
        unset: &NameSet,
        moved: &NameSet,
        returns: Returns,
    ) -> f64 {
        let count = |names: &NameSet| names.iter().count();
        let rewarded = count(moved).min(FULL_REWARD) as f64;
        let extra_moved = count(moved).saturating_sub(FULL_REWARD) as f64;
        let extra_inputs = count(inputs).saturating_sub(3) as f64;
        let extra_outputs = count(outputs).saturating_sub(1) as f64;
        let extra_ideas = self.count_ideas(outputs).saturating_sub(1) as f64;
        let updated = count(updated) as f64;
        // More variables that move away make up for the ones that cross. They never
        // make up for unrelated ideas, or else the longest mixture would win.
        let crossing = 0.08 * extra_inputs + 0.2 * extra_outputs + 0.15 * updated;
        let mut confidence =
            0.7 + 0.07 * rewarded - (crossing - 0.07 * extra_moved).max(0.0) - 0.15 * extra_ideas;

        if starts_paragraph(self.subject.source, self.range.start()) {
            confidence += 0.03;
        }

        if ends_paragraph(self.subject.source, self.range.end()) {
            confidence += 0.03;
        }

        if returns == Returns::WithSignal {
            confidence -= SIGNAL_PENALTY;
        }

        if !unset.is_empty() {
            confidence = confidence.min(UNSET_CONFIDENCE);
        }

        confidence.clamp(0.05, 0.95)
    }

    /// Check if a split would mostly move the problem, or rename a single step.
    fn has_little_benefit(&self, share: f64) -> bool {
        let is_single_step = matches!(self.statements, [only] if !only.is_compound);

        is_single_step || share > LARGE_SHARE
    }

    /// Count the groups of statements that share no variables that they write or change.
    fn count_ideas(&self, outputs: &NameSet) -> usize {
        let mut shared = self.join(|uses| &uses.written);
        shared.extend(&self.join(|uses| &uses.changed));
        // Checks do one thing together, even if each one looks at something else.
        let guards = self.subject.flow.names.len();
        let mut ideas: Vec<NameSet> = Vec::new();

        for (index, uses) in self.uses.iter().enumerate() {
            let mut idea = uses.touched.and(&shared);

            if self.is_guard(index, outputs) {
                idea.insert(guards);
            }

            ideas.retain(|other| {
                let is_unrelated = other.and(&idea).is_empty();

                if !is_unrelated {
                    idea.extend(other);
                }

                is_unrelated
            });
            ideas.push(idea);
        }

        ideas.len()
    }

    /// Check if a statement is only here to decide whether the function goes on.
    fn is_guard(&self, index: usize, outputs: &NameSet) -> bool {
        let uses = &self.uses[index];

        (uses.raises || uses.returns)
            && uses.changed.is_empty()
            && uses.written.and(outputs).is_empty()
            && self.uses.iter().enumerate().all(|(other, others)| {
                other == index
                    || (others.written.and(&uses.touched).is_empty()
                        && others.changed.and(&uses.touched).is_empty()
                        && uses.written.and(&others.touched).is_empty())
            })
    }
}

impl Crossing {
    /// Follow one copy of a run, which stops before the step at `end`.
    fn add(&mut self, subject: &Subject, trace: &Trace, end: usize) {
        let steps = &subject.flow.steps;

        if let Some(before) = &subject.known[trace.start] {
            self.maybe_ready.extend(&before.maybe_written);
            self.captured_before.extend(&before.captured);
            self.unready
                .extend(&subject.everything.without(&before.written));
        }

        for index in trace.start..end {
            let Some(before) = &trace.known[index - trace.start] else {
                continue;
            };

            match steps[index].event {
                Event::Read(name) if !before.written.contains(name) => self.read.insert(name),
                Event::Return(value) => {
                    self.returns_none |= match value {
                        Value::NeverNone => false,
                        Value::Name(name) => !subject.known[index]
                            .as_ref()
                            .is_some_and(|known| known.not_none.contains(name)),
                        Value::Unknown => true,
                    }
                }
                _ => {}
            }

            for (next, route) in &steps[index].next {
                if (trace.start..end).contains(next) {
                    continue;
                }

                let after = before.after(&steps[index].event);
                self.leave(&after, &subject.needed[*next], *route);
                self.changed_after_capture
                    .extend(&after.captured.and(&subject.rewritten[*next]));
                // Falling off the end of a function is the same as `return None`.
                self.continues |= *route == Route::Onward && *next + 1 != steps.len();
            }
        }
    }

    fn leave(&mut self, after: &Known, needed: &NameSet, route: Route) {
        self.returns |= route == Route::Returning;

        if route == Route::Onward {
            self.needed.extend(needed);
            self.outputs.extend(&after.maybe_written.and(needed));
            self.kept.extend(&needed.without(&after.written));
        } else {
            self.lost.extend(&after.maybe_written.and(needed));
            self.needed_early.extend(needed);
        }
    }

    /// Decide what the caller does with the result. It is empty if nothing would work.
    fn find_returns(&self) -> Option<Returns> {
        match (self.returns, self.continues) {
            (false, _) => Some(Returns::Never),
            (true, false) => Some(Returns::Always),
            // The result cannot be both an early return and a value to carry on with.
            _ if !self.outputs.is_empty() => None,
            _ if self.returns_none => Some(Returns::WithSignal),
            _ => Some(Returns::IfNotNone),
        }
    }
}

#[allow(clippy::cast_precision_loss)]
fn share(part: usize, whole: usize) -> f64 {
    part as f64 / whole.max(1) as f64
}

/// Check if the line above `offset` is blank, a comment or opens an indented body.
fn starts_paragraph(source: &str, offset: TextSize) -> bool {
    let above = source[..offset.to_usize()].lines().rev().nth(1);

    above.is_none_or(|line| {
        let line = line.trim();

        line.is_empty() || line.starts_with('#') || line.ends_with(':')
    })
}

/// Check if the line below `offset` is blank, a comment or missing.
fn ends_paragraph(source: &str, offset: TextSize) -> bool {
    let below = source[offset.to_usize()..].lines().nth(1);

    below.is_none_or(|line| line.trim().is_empty() || line.trim().starts_with('#'))
}

pub mod planner;
mod safety;
