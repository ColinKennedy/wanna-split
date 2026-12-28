//! Print the facts that `experiments/fit_evidence.py` learns from.
//!
//! The first line names the facts. Every other line holds the complete ranges
//! of the first function in one file.
use read_that_back::splits::planner::evidence::facts::{survey, NAMES};
use std::{env, fs};

fn main() {
    println!("{}", serde_json::json!(NAMES.as_slice()));
    for path in env::args().skip(1) {
        let source = fs::read_to_string(&path).unwrap_or_else(|error| panic!("{path}: {error}"));
        let found = survey(&source).unwrap_or_else(|error| panic!("{path}: {error}"));
        println!("{}", serde_json::json!(found));
    }
}
