//! Find groups of Python statements worth extracting into private helpers.
//!
//! [`splits::planner::analyze`] returns alternative plans for each function.
//! [`splits::planner::render`] describes what crosses each proposed boundary.

pub mod cleanup;
pub mod codes;
pub mod dataflow;
pub mod functions;
pub mod graph;
pub mod splits;
pub mod words;
