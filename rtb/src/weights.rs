//! Decide how much each part of a function adds to its reading time.

use std::collections::BTreeMap;
use std::fmt::Write as _;
use std::str::FromStr;

use clap::ValueEnum;
use serde::Deserialize;

/// Something in a function that can be weighed on its own.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Deserialize, ValueEnum)]
#[serde(rename_all = "kebab-case")]
pub enum Part {
    /// The words in names, such as `get_foo`.
    Names,
    /// Python's own words, such as `if` and `return`.
    Keywords,
    /// Operators between two values, such as `+` and `==`.
    Operators,
    /// Numbers.
    Numbers,
    /// The text inside of strings.
    Strings,
    /// Type annotations.
    Annotations,
    /// The `force` in `copy(path, force=True)`.
    ArgumentNames,
    /// Call arguments that only pass a value along, such as `path`.
    PlainArguments,
    /// The `os.path.` in `os.path.join()`, for anything that the file imports.
    ImportNamespaces,
}

/// What every part counts for, unless a person says otherwise.
///
/// Argument names are free. Otherwise, a function would score better for hiding
/// what its arguments mean.
pub const PRESET: [(Part, f64); 9] = [
    (Part::Names, 1.0),
    (Part::Keywords, 1.0),
    (Part::Operators, 1.0),
    (Part::Numbers, 1.0),
    (Part::Strings, 1.0),
    (Part::Annotations, 1.0),
    (Part::ArgumentNames, 0.0),
    (Part::PlainArguments, 1.0),
    (Part::ImportNamespaces, 1.0),
];

/// Changes to the [`PRESET`]. 1 is in full, 0 is free and below 0 is a reward.
#[derive(Debug, Clone, Default, PartialEq, Deserialize)]
#[serde(transparent)]
pub struct Weights(BTreeMap<Part, f64>);

impl Weights {
    /// Get the weight of `part`, from the preset if it was not changed.
    #[must_use]
    pub fn get(&self, part: Part) -> f64 {
        let preset = PRESET.iter().find(|(other, _)| *other == part);

        self.0
            .get(&part)
            .copied()
            .or(preset.map(|(_, weight)| *weight))
            .unwrap_or(1.0)
    }

    /// Write every weight as settings that can be pasted into `pyproject.toml`.
    #[must_use]
    pub fn to_toml(&self) -> String {
        let mut text = String::from("[tool.read-that-back.weights]\n");

        for (part, _) in PRESET {
            let _ = writeln!(text, "{} = {:?}", name_part(part), self.get(part));
        }

        text
    }

    /// Get the weight of a word that belongs to all of `parts` at once.
    ///
    /// The weights multiply. A reward stays a reward, even next to another one.
    #[must_use]
    pub fn combine(&self, parts: &[Part]) -> f64 {
        let weights: Vec<f64> = parts.iter().map(|part| self.get(*part)).collect();
        let size: f64 = weights.iter().map(|weight| weight.abs()).product();
        let is_reward = weights.iter().any(|weight| *weight < 0.0);

        if is_reward {
            -size
        } else {
            size
        }
    }

    /// Fill in anything missing here with the weights of `other`.
    #[must_use]
    pub fn or(mut self, other: Self) -> Self {
        for (part, weight) in other.0 {
            self.0.entry(part).or_insert(weight);
        }

        self
    }

    /// Check that every weight is an ordinary number.
    #[must_use]
    pub fn are_finite(&self) -> bool {
        self.0.values().all(|weight| weight.is_finite())
    }
}

impl FromIterator<(Part, f64)> for Weights {
    fn from_iter<I: IntoIterator<Item = (Part, f64)>>(weights: I) -> Self {
        Self(weights.into_iter().collect())
    }
}

/// One `part=weight` from the command line.
#[derive(Debug, Clone, Copy)]
pub struct Assignment(pub Part, pub f64);

impl FromStr for Assignment {
    type Err = String;

    fn from_str(text: &str) -> Result<Self, Self::Err> {
        let (name, weight) = text
            .split_once('=')
            .ok_or("expected PART=WEIGHT, such as strings=0.5")?;
        let part = Part::from_str(name, false).map_err(|_| {
            format!(
                "\"{name}\" is not a part. Expected one of: {}",
                part_names().join(", ")
            )
        })?;
        let weight = weight
            .parse()
            .map_err(|_| format!("\"{weight}\" is not a number"))?;

        Ok(Self(part, weight))
    }
}

fn part_names() -> Vec<String> {
    Part::value_variants()
        .iter()
        .copied()
        .map(name_part)
        .collect()
}

fn name_part(part: Part) -> String {
    part.to_possible_value()
        .map(|value| value.get_name().to_string())
        .unwrap_or_default()
}
