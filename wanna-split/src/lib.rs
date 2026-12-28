//! Estimate how long a person takes to read each Python function.
//!
//! The estimate counts the words that a person would say if they read the code
//! out loud. Functions that take too long come with recommended places to split.

pub mod codes;
pub mod dataflow;
pub mod functions;
pub mod graph;
pub mod report;
pub mod score;
pub mod speech;
pub mod splits;
pub mod weights;
pub mod words;
