//! Score how long each function takes to read.

use ruff_python_ast::{Mod, PythonVersion};
use ruff_python_parser::{parse, Mode, ParseError, ParseOptions};
use ruff_text_size::{Ranged, TextRange};

use crate::dataflow;
use crate::functions::{find_functions, Function};
use crate::speech::{read_aloud, SpokenWord};
use crate::splits::{self, Split};
use crate::weights::{Part, Weights};

/// How reading time is measured and judged.
#[derive(Debug, Clone)]
pub struct Settings {
    /// How fast a person reads code.
    pub words_per_minute: f64,
    /// Functions that take longer than this many seconds deserve a look.
    pub soft_limit: f64,
    /// Functions that take longer than this many seconds must change.
    pub hard_limit: f64,
    /// How much each part of a function counts.
    pub weights: Weights,
}

impl Default for Settings {
    fn default() -> Self {
        Self {
            words_per_minute: 200.0,
            soft_limit: 30.0,
            hard_limit: 45.0,
            weights: Weights::default(),
        }
    }
}

/// How a function compares to the limits.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Verdict {
    /// Within both limits.
    Fine,
    /// Over the soft limit only.
    Soft,
    /// Over the hard limit.
    Hard,
}

/// The reading time of one function.
#[derive(Debug)]
pub struct Score {
    /// The dotted name, such as `MyClass.run`.
    pub name: String,
    /// Where the function is.
    pub range: TextRange,
    /// Every word a person would say, in order.
    pub words: Vec<String>,
    /// How many of `words` are in arguments that only pass a value along.
    pub argument_words: usize,
    /// The estimated reading time.
    pub seconds: f64,
    /// How the reading time compares to the limits.
    pub verdict: Verdict,
    /// Where to split the function, if it takes too long to read.
    pub splits: Vec<Split>,
}

/// Score every function in some Python source code.
///
/// # Errors
///
/// If `source` is not valid Python.
pub fn score_source(source: &str, settings: &Settings) -> Result<Vec<Score>, ParseError> {
    // The newest grammar accepts the most code. The default rejects newer syntax.
    let options = ParseOptions::from(Mode::Module).with_target_version(PythonVersion::latest());
    let parsed = parse(source, options)?;
    let Mod::Module(module) = parsed.syntax() else {
        return Ok(Vec::new());
    };

    let scores = find_functions(&module.body)
        .into_iter()
        .map(|function| {
            let tokens = parsed.tokens().in_range(function.node.range());
            let spoken = read_aloud(source, tokens, &function.docstrings);

            score_function(source, function, &spoken, settings)
        })
        .collect();

    Ok(scores)
}

fn score_function(
    source: &str,
    function: Function,
    spoken: &[SpokenWord],
    settings: &Settings,
) -> Score {
    let argument_words = count_argument_words(&function, spoken);
    let seconds = estimate_seconds(&function, spoken, settings);
    let verdict = judge(seconds, settings);
    let splits = if verdict == Verdict::Fine {
        Vec::new()
    } else {
        splits::recommend(source, &dataflow::trace(function.node), spoken)
    };

    Score {
        name: function.name,
        range: function.node.range(),
        words: spoken.iter().map(|word| word.text.clone()).collect(),
        argument_words,
        seconds,
        verdict,
        splits,
    }
}

fn count_argument_words(function: &Function, spoken: &[SpokenWord]) -> usize {
    let is_argument = |word: &&SpokenWord| {
        function
            .plain_arguments
            .iter()
            .any(|argument| argument.contains_range(word.range))
    };

    spoken.iter().filter(is_argument).count()
}

fn estimate_seconds(function: &Function, spoken: &[SpokenWord], settings: &Settings) -> f64 {
    let words: f64 = spoken
        .iter()
        .map(|word| settings.weights.combine(&find_parts(function, word)))
        .sum();

    // Rewards can cancel out the rest of a function but they never save time.
    words.max(0.0) * 60.0 / settings.words_per_minute
}

/// Get everything that `word` is a part of. It can be several things at once.
fn find_parts(function: &Function, word: &SpokenWord) -> Vec<Part> {
    let surroundings = [
        (Part::Annotations, &function.annotations),
        (Part::ArgumentNames, &function.argument_names),
        (Part::PlainArguments, &function.plain_arguments),
        (Part::ImportNamespaces, &function.import_namespaces),
    ];
    let mut parts = vec![word.part];

    for (part, ranges) in surroundings {
        if ranges.iter().any(|range| range.contains_range(word.range)) {
            parts.push(part);
        }
    }

    parts
}

fn judge(seconds: f64, settings: &Settings) -> Verdict {
    if seconds > settings.hard_limit {
        Verdict::Hard
    } else if seconds > settings.soft_limit {
        Verdict::Soft
    } else {
        Verdict::Fine
    }
}
