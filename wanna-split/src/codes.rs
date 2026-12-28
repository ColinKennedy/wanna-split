//! The stable code of every kind of finding, and what each one means.

use crate::splits::{CAREFUL_CONFIDENCE, CLEAN_CONFIDENCE};

/// A kind of finding. The meaning of a code never changes once it is assigned.
#[derive(Debug, Default, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Code {
    /// The function takes longer to read than the soft limit.
    OverSoftLimit,
    /// The function takes longer to read than the hard limit.
    OverHardLimit,
    /// Few values cross.
    #[default]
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
    /// The helper does work without producing a value for the caller.
    Effect,
    /// Changes to an input are visible to the caller.
    Mutation,
    /// Several sites can call the same helper.
    Reuse,
    /// A generator body delegates to a helper.
    YieldFrom,
    /// The helper owns a nested function and its captures.
    Closure,
    /// The helper produces several values together.
    MultipleOutputs,
}

impl serde::Serialize for Code {
    fn serialize<S: serde::Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(self.name())
    }
}

/// The documentation of one code.
struct Rule {
    title: &'static str,
    why: &'static str,
    fix: &'static str,
}

impl Code {
    /// Every code, in order.
    pub const ALL: [Self; 15] = [
        Self::OverSoftLimit,
        Self::OverHardLimit,
        Self::Clean,
        Self::SharesVariables,
        Self::Tangled,
        Self::OnlyChecks,
        Self::ReturnsAlways,
        Self::ReturnsEarly,
        Self::ReturnsEarlyWithSignal,
        Self::Effect,
        Self::Mutation,
        Self::Reuse,
        Self::YieldFrom,
        Self::Closure,
        Self::MultipleOutputs,
    ];

    /// Get the text to search for, such as `WS101`.
    #[must_use]
    pub fn name(self) -> &'static str {
        match self {
            Self::OverSoftLimit => "WS101",
            Self::OverHardLimit => "WS102",
            Self::Clean => "WS201",
            Self::SharesVariables => "WS202",
            Self::Tangled => "WS203",
            Self::OnlyChecks => "WS204",
            Self::ReturnsAlways => "WS205",
            Self::ReturnsEarly => "WS206",
            Self::ReturnsEarlyWithSignal => "WS207",
            Self::Effect => "WS208",
            Self::Mutation => "WS209",
            Self::Reuse => "WS210",
            Self::YieldFrom => "WS211",
            Self::Closure => "WS212",
            Self::MultipleOutputs => "WS213",
        }
    }

    /// Only split recommendations are emitted by the planner CLI.
    pub fn split_rules() -> impl Iterator<Item = Self> {
        Self::ALL
            .into_iter()
            .filter(|code| code.name().starts_with("WS2"))
    }

    #[must_use]
    pub fn title(self) -> &'static str {
        self.rule().title
    }

    #[must_use]
    pub fn matches(self, selector: &str) -> bool {
        selector == "ALL" || (selector.starts_with("WS") && self.name().starts_with(selector))
    }

    /// Check exact codes and prefixes uniformly in configuration, flags and comments.
    pub fn validate_selector(selector: &str) -> Result<(), String> {
        if selector.is_empty() {
            Err("expected a rule such as WS201 in ignore[WS201]".into())
        } else if Self::split_rules().any(|code| code.matches(selector)) {
            Ok(())
        } else {
            Err(format!(
                "unknown split rule {selector:?}. Run wanna-split --rules to list available rules"
            ))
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
                      the WS2xx suggestions below it. Leave the function alone if it is one \
                      idea that reads well from top to bottom.",
            },
            Self::OverHardLimit => Rule {
                title: "The function is over the hard limit",
                why: LONG,
                fix: "Move whole ideas into functions of their own until it is under the limit, \
                      starting with the WS2xx suggestions below it. Merging lines or \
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
            Self::Effect => Rule {
                title: "Work done for its side effects",
                why: "The details can stay together behind one call.",
                fix: "Call the helper at the original site. Preserve the order of effects.",
            },
            Self::Mutation => Rule {
                title: "Updates to a caller-owned object",
                why: "The changes to the input are part of the helper's result.",
                fix: "Pass the original object and preserve the order of updates.",
            },
            Self::Reuse => Rule {
                title: "Repeated work that can share a helper",
                why: "The same steps appear in several places.",
                fix: "Call one helper at each site with its own inputs.",
            },
            Self::YieldFrom => Rule {
                title: "Generator body",
                why: "The branch can delegate while keeping iteration lazy.",
                fix: "Use yield from at the original site.",
            },
            Self::Closure => Rule {
                title: "Local function and its captures",
                why: "A nested definition and its captured names can move together.",
                fix: "Keep the definition and the bindings it closes over in the same scope.",
            },
            Self::MultipleOutputs => Rule {
                title: "Several values produced together",
                why: "The caller needs several results from the same operation.",
                fix: "Return the values together only if they describe a single step.",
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
