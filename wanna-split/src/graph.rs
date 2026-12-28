//! Follow every path that a function can take, and what is known along the way.
//!
//! A function is a list of small steps. Each step says which steps may run next,
//! including the ones that an error or a `return` leads to.

use std::ops::Range;
use std::rc::Rc;

/// Variables by number. Most functions fit in a single word, so the
/// common case avoids allocating storage when combining sets along a path.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct NameSet {
    first: u64,
    rest: Vec<u64>,
}

const BITS: usize = u64::BITS as usize;

impl NameSet {
    /// Add one variable.
    pub fn insert(&mut self, name: usize) {
        let mask = 1 << (name % BITS);
        if name < BITS {
            self.first |= mask;
        } else {
            let index = name / BITS - 1;
            if self.rest.len() <= index {
                self.rest.resize(index + 1, 0);
            }
            self.rest[index] |= mask;
        }
    }

    /// Take away one variable.
    pub fn remove(&mut self, name: usize) {
        let mask = !(1u64 << (name % BITS));
        if name < BITS {
            self.first &= mask;
        } else if let Some(bits) = self.rest.get_mut(name / BITS - 1) {
            *bits &= mask;
        }
    }

    /// Check for one variable.
    #[must_use]
    pub fn contains(&self, name: usize) -> bool {
        let bits = if name < BITS {
            self.first
        } else {
            self.rest.get(name / BITS - 1).copied().unwrap_or(0)
        };
        bits & (1 << (name % BITS)) != 0
    }

    /// Add everything in `other`.
    pub fn extend(&mut self, other: &Self) {
        self.first |= other.first;
        if self.rest.len() < other.rest.len() {
            self.rest.resize(other.rest.len(), 0);
        }
        for (bits, more) in self.rest.iter_mut().zip(&other.rest) {
            *bits |= more;
        }
    }

    /// Get what is in both.
    #[must_use]
    pub fn and(&self, other: &Self) -> Self {
        Self {
            first: self.first & other.first,
            rest: self
                .rest
                .iter()
                .zip(&other.rest)
                .map(|(a, b)| a & b)
                .collect(),
        }
    }

    /// Get what is only in this one.
    #[must_use]
    pub fn without(&self, other: &Self) -> Self {
        let others = other.rest.iter().chain(std::iter::repeat(&0));
        Self {
            first: self.first & !other.first,
            rest: self.rest.iter().zip(others).map(|(a, b)| a & !b).collect(),
        }
    }

    /// Check if there are no variables.
    #[must_use]
    pub fn is_empty(&self) -> bool {
        self.first == 0 && self.rest.iter().all(|bits| *bits == 0)
    }

    /// Get every variable in order, skipping gaps between set bits.
    pub fn iter(&self) -> impl Iterator<Item = usize> + '_ {
        std::iter::once(self.first)
            .chain(self.rest.iter().copied())
            .enumerate()
            .flat_map(|(index, mut bits)| {
                std::iter::from_fn(move || {
                    if bits == 0 {
                        return None;
                    }
                    let bit = bits.trailing_zeros() as usize;
                    bits &= bits - 1;
                    Some(index * BITS + bit)
                })
            })
    }
}

impl FromIterator<usize> for NameSet {
    fn from_iter<T: IntoIterator<Item = usize>>(names: T) -> Self {
        let mut set = Self::default();
        names.into_iter().for_each(|name| set.insert(name));

        set
    }
}

/// What is known about the value of a `return`, from its own text.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Value {
    /// It is never `None`, such as a list or `False`.
    NeverNone,
    /// It is whatever this variable holds.
    Name(usize),
    /// It could be anything.
    Unknown,
}

/// The one thing that a step does.
#[derive(Debug, Clone)]
pub enum Event {
    /// The step only joins others together.
    Nothing,
    /// The variable's value is used.
    Read(usize),
    /// The variable is given a value.
    Write(usize),
    /// The variable's value is probably modified in place, such as `names.add(name)`.
    Change(usize),
    /// The variable no longer has a value, because of `del`.
    Delete(usize),
    /// The variable no longer has a value, because its `except ... as` is over.
    Expire(usize),
    /// Code that runs later, such as a nested function, uses these variables.
    Capture(NameSet),
    /// The code waits, which only an `async` function can do.
    Await,
    /// The code around this step proves that these variables are not `None`.
    NotNone(NameSet),
    /// A `return`.
    Return(Value),
    /// A `raise` or an `assert`.
    Raise,
}

/// Why one step runs after another.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Route {
    /// The code carries on.
    Onward,
    /// A `return` is leaving the function.
    Returning,
    /// An error is looking for something that catches it.
    Raising,
}

/// One small part of a statement.
#[derive(Debug, Clone)]
pub struct Step {
    /// What the step does.
    pub event: Event,
    /// Every step that may run next.
    pub next: Vec<(usize, Route)>,
}

/// What has happened by the time that a step runs.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Known {
    /// Written on at least one of the paths that lead here.
    pub maybe_written: NameSet,
    /// Written on every path that leads here.
    pub written: NameSet,
    /// Certain to hold something other than `None`.
    pub not_none: NameSet,
    /// Used by a nested function that might already exist.
    pub captured: NameSet,
}

impl Known {
    /// Get what is known once `event` is done.
    ///
    /// Most steps change nothing, so they share the result instead of copying it.
    #[must_use]
    pub fn after(self: &Rc<Self>, event: &Event) -> Rc<Self> {
        let mut shared = Rc::clone(self);

        match event {
            Event::Write(name) => {
                let known = Rc::make_mut(&mut shared);
                known.maybe_written.insert(*name);
                known.written.insert(*name);
                known.not_none.remove(*name);
            }
            Event::Delete(name) | Event::Expire(name) => {
                let known = Rc::make_mut(&mut shared);
                known.maybe_written.remove(*name);
                known.written.remove(*name);
                known.not_none.remove(*name);
            }
            Event::Capture(names) => Rc::make_mut(&mut shared).captured.extend(names),
            Event::NotNone(names) => Rc::make_mut(&mut shared).not_none.extend(names),
            _ => {}
        }

        shared
    }

    /// Keep only what is true for both paths. Returns whether anything changed.
    fn join(&mut self, other: &Self) -> bool {
        let before = self.clone();
        self.maybe_written.extend(&other.maybe_written);
        self.captured.extend(&other.captured);
        self.written = self.written.and(&other.written);
        self.not_none = self.not_none.and(&other.not_none);

        *self != before
    }
}

/// Follow `steps` from the start of `range`, without ever leaving it.
///
/// The result has what is known before each step of `range`. It is empty for
/// steps that never run.
#[must_use]
pub fn follow(steps: &[Step], range: &Range<usize>, start: Known) -> Vec<Option<Rc<Known>>> {
    let mut known = vec![None; range.len()];

    if let Some(first) = known.first_mut() {
        *first = Some(Rc::new(start));
    }

    loop {
        let mut must_repeat = false;

        for index in range.clone() {
            let Some(before) = &known[index - range.start] else {
                continue;
            };
            let after = before.after(&steps[index].event);

            for (next, _) in &steps[index].next {
                if !range.contains(next) {
                    continue;
                }

                let has_changed = match &mut known[next - range.start] {
                    Some(found) if Rc::ptr_eq(found, &after) => false,
                    Some(found) => Rc::make_mut(found).join(&after),
                    empty => {
                        *empty = Some(Rc::clone(&after));
                        true
                    }
                };
                // Later steps are still to come but earlier ones need another turn.
                must_repeat |= has_changed && *next <= index;
            }
        }

        if !must_repeat {
            return known;
        }
    }
}

/// Get the variables whose current value may still be read, before each step.
#[must_use]
pub fn find_needed(steps: &[Step]) -> Vec<NameSet> {
    look_ahead(steps, |names, event| match event {
        Event::Write(name) => names.remove(*name),
        Event::Read(name) => names.insert(*name),
        _ => {}
    })
}

/// Get the variables that may still be given a value, at or after each step.
#[must_use]
pub fn find_rewritten(steps: &[Step]) -> Vec<NameSet> {
    look_ahead(steps, |names, event| match event {
        Event::Write(name) | Event::Delete(name) | Event::Expire(name) => names.insert(*name),
        _ => {}
    })
}

/// Collect names from the end of the function to its start, over every path.
fn look_ahead(steps: &[Step], update: fn(&mut NameSet, &Event)) -> Vec<NameSet> {
    let mut found = vec![NameSet::default(); steps.len()];

    loop {
        let mut must_repeat = false;

        for (index, step) in steps.iter().enumerate().rev() {
            let mut names = NameSet::default();

            for (next, _) in &step.next {
                names.extend(&found[*next]);
            }

            update(&mut names, &step.event);

            if !names.without(&found[index]).is_empty() {
                found[index].extend(&names);
                must_repeat = true;
            }
        }

        if !must_repeat {
            return found;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::NameSet;

    #[test]
    fn names_remain_distinct_across_word_boundaries() {
        let mut names: NameSet = [128, 63, 0, 64, 63, 255, 127].into_iter().collect();
        assert_eq!(names.iter().collect::<Vec<_>>(), [0, 63, 64, 127, 128, 255]);
        let other: NameSet = [0, 1, 63, 64, 65].into_iter().collect();
        assert_eq!(names.and(&other).iter().collect::<Vec<_>>(), [0, 63, 64]);
        assert_eq!(
            names.without(&other).iter().collect::<Vec<_>>(),
            [127, 128, 255]
        );
        assert_eq!(other.without(&names).iter().collect::<Vec<_>>(), [1, 65]);
        let mut combined = other.clone();
        combined.extend(&names);
        names.extend(&other);
        assert_eq!(names, combined);
        names.remove(320);
        for id in [0, 1, 63, 64, 65, 127, 128, 255] {
            assert!(names.contains(id));
            names.remove(id);
            assert!(!names.contains(id));
        }
        assert!(names.is_empty());
        assert_eq!(names.iter().next(), None);
    }
}
