//! The stable code of every kind of finding, and what each one means.

use crate::splits::{CAREFUL_CONFIDENCE, CLEAN_CONFIDENCE};

/// A kind of finding. The meaning of a code never changes once it is assigned.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Code {
    /// The function takes longer to read than the soft limit.
    OverSoftLimit,
    /// The function takes longer to read than the hard limit.
    OverHardLimit,
    /// Few values cross.
    Clean,
    /// Some values cross.
    SharesVariables,
    /// Too many values cross.
    Tangled,
    /// Every statement only checks something and raises an error.
    OnlyChecks,
    /// The caller returns whatever the new function returns.
    ReturnsAlways,
    /// The caller returns the result unless it is `None`.
    ReturnsEarly,
    /// The caller cannot tell from the result alone whether to return it.
    ReturnsEarlyWithSignal,
}

/// The documentation of one code.
struct Rule {
    title: &'static str,
    why: &'static str,
    fix: &'static str,
}

impl Code {
    /// Every code, in order.
    pub const ALL: [Self; 9] = [
        Self::OverSoftLimit,
        Self::OverHardLimit,
        Self::Clean,
        Self::SharesVariables,
        Self::Tangled,
        Self::OnlyChecks,
        Self::ReturnsAlways,
        Self::ReturnsEarly,
        Self::ReturnsEarlyWithSignal,
    ];

    /// Get the text to search for, such as `RTB101`.
    #[must_use]
    pub fn name(self) -> &'static str {
        match self {
            Self::OverSoftLimit => "RTB101",
            Self::OverHardLimit => "RTB102",
            Self::Clean => "RTB201",
            Self::SharesVariables => "RTB202",
            Self::Tangled => "RTB203",
            Self::OnlyChecks => "RTB204",
            Self::ReturnsAlways => "RTB205",
            Self::ReturnsEarly => "RTB206",
            Self::ReturnsEarlyWithSignal => "RTB207",
        }
    }

    /// Say what the caller of the new function has to do because of a `return`.
    #[must_use]
    pub fn caller_must(self) -> Option<&'static str> {
        match self {
            Self::ReturnsAlways => Some("return the new function's result right away"),
            Self::ReturnsEarly => Some(
                "return the new function's result if it is not None, and carry on if it is \
                 (the new function returns None on every path that carries on)",
            ),
            Self::ReturnsEarlyWithSignal => Some(
                "ask the new function for two things, whether to stop and the value to \
                 return, and return that value only when told to stop (it can be None)",
            ),
            _ => None,
        }
    }

    /// Write the documentation of this code.
    #[must_use]
    pub fn explain(self) -> String {
        let rule = self.rule();

        format!(
            "{} {}\n  Why: {}\n  Fix: {}\n",
            self.name(),
            rule.title,
            rule.why,
            rule.fix
        )
    }

    fn rule(self) -> Rule {
        match self {
            Self::OverSoftLimit => Rule {
                title: "The function is over the soft limit",
                why: LONG,
                fix: "Consider moving whole ideas into functions of their own, starting with \
                      the RTB2xx suggestions below it. Leave the function alone if it is one \
                      idea that reads well from top to bottom.",
            },
            Self::OverHardLimit => Rule {
                title: "The function is over the hard limit",
                why: LONG,
                fix: "Move whole ideas into functions of their own until it is under the limit, \
                      starting with the RTB2xx suggestions below it. Merging lines or \
                      shortening names does not help the reader.",
            },
            Self::Clean => Rule {
                title: "Lines that separate cleanly",
                why: "Few values go in, at most a few come out, and the reader of the original \
                      function no longer needs to follow what happens in between.",
                fix: "Move the lines into a new function that takes `needs` and returns `gives \
                      back`.",
            },
            Self::SharesVariables => Rule {
                title: "Lines that share some variables with the code around them",
                why: "The lines are a possible function, but enough values cross that one is \
                      easy to miss.",
                fix: "Check every listed value before you move the lines. Moving a statement \
                      or two across the boundary first may give a cleaner cut.",
            },
            Self::Tangled => Rule {
                title: "Lines that are tangled with the code around them",
                why: "So many values cross that a new function would be hard to understand and \
                      moving the lines could change behavior.",
                fix: "Do not move the lines as they are. Untangle the shared values first, or \
                      leave the lines where they are.",
            },
            Self::OnlyChecks => Rule {
                title: "Checks that only raise errors",
                why: "The checks give nothing back, so the reader can skip them and get to what \
                      the function does.",
                fix: "Move the checks into a new function that takes `needs`, and call it as a \
                      statement of its own. Keep the call where the checks were so that errors \
                      still happen first.",
            },
            Self::ReturnsAlways => Rule {
                title: "Lines that finish the function",
                why: "No code runs after these lines. Every path through them returns, raises \
                      or reaches the end of the function.",
                fix: "Move the lines and return the new function's result. Without that \
                      `return`, the original function gives back None instead.",
            },
            Self::ReturnsEarly => Rule {
                title: "Lines that sometimes return early",
                why: "Some paths return and others carry on. The returned value is never None, \
                      so None is free to mean \"carry on\".",
                fix: "Make the new function return None on every path that carries on. After \
                      the call, return the result if it `is not None`. A plain truth test is \
                      not enough, because a value such as 0 or an empty list can be a real \
                      result.",
            },
            Self::ReturnsEarlyWithSignal => Rule {
                title: "Lines that sometimes return early, possibly with None",
                why: "Some paths return and others carry on, but the returned value may be \
                      None. The caller cannot tell the two apart from that value.",
                fix: "Prefer to leave the lines, or to move fewer of them so that the `return` \
                      stays behind. Otherwise give back both whether to stop and the value, and \
                      check the first one after the call.",
            },
        }
    }
}

const LONG: &str = "A reader has to keep a long function in their head to change any part of it \
                    safely. The time is an estimate from the words a person would say if they \
                    read the code out loud.";

/// Explain what the confidence of a split means.
#[must_use]
pub fn explain_confidence() -> String {
    format!(
        "How cleanly the variables separate, from 0 to 1. It is not a probability and does not \
         say how useful the split is. From {CLEAN_CONFIDENCE} it is \"clean\". From \
         {CAREFUL_CONFIDENCE} it \"shares variables\", so check each one. Below that it is \
         \"tangled\"."
    )
}
