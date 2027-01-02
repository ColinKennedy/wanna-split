//! Print the ranges that can move safely, for `experiments/fixtures.py`.
//!
//! Each line holds the ranges of one file, whether or not they are worth it.
use std::{env, fs};
use wanna_split::splits::planner::evidence::names::survey;

fn main() {
    for path in env::args().skip(1) {
        let source = fs::read_to_string(&path).unwrap_or_else(|error| panic!("{path}: {error}"));
        let found = survey(&source).unwrap_or_else(|error| panic!("{path}: {error}"));
        let ranges: Vec<_> = found
            .iter()
            .map(|op| {
                serde_json::json!({
                    "function": op.function,
                    "start": op.start,
                    "end": op.end,
                    "inputs": op.inputs,
                    "outputs": op.outputs,
                })
            })
            .collect();
        println!("{}", serde_json::json!(ranges));
    }
}
