//! Written by `experiments/fit_evidence.py`. Run it again instead of editing.
pub(super) const WEIGHTS: [f64; 49] = [
    -0.19, // constant
    -0.06, // hides a name
    0.65,  // hides two names
    -0.16, // private values with a reused name
    -0.83, // inputs
    0.01,  // one input
    -0.23, // no input
    -0.30, // inputs that are locals
    -0.18, // last use of a local input
    -0.81, // previous step works on the output
    -0.98, // outputs
    -0.29, // two outputs
    -0.58, // no output
    -0.67, // changes an input
    1.62,  // chooses the output in several places
    -0.88, // several steps write the output
    0.72,  // only the next step needs the output
    -0.74, // next step replaces the output
    -0.18, // next step returns the output
    0.23,  // next step is unrelated
    -1.39, // names shared with the previous step
    -0.00, // names shared with the next step
    -2.18, // finishes the function
    -0.55, // only checks
    -0.78, // steps that no value connects
    0.85,  // only calls
    -0.46, // starts with an effect
    0.61,  // starts with a check
    -0.80, // ends while changing a value
    0.32,  // one compound statement
    0.30,  // one if statement
    -0.06, // ends with a compound statement
    -0.07, // ends with a loop
    -0.19, // ends with a try
    0.26,  // ends with a with
    0.07,  // compound statements
    0.61,  // a whole block
    0.08,  // depth
    0.55,  // log of the lines
    5.29,  // share of the function
    -7.84, // share of the function, squared
    0.55,  // works on its own object
    -0.37, // two long steps in a row
    -1.64, // a whole block that chooses the output
    1.05,  // a whole block that finishes the function
    1.23,  // hides a name, by names shared with the previous step
    -3.62, // starts with a check, several steps write the output
    -2.25, // two outputs, by steps that no value connects
    -2.97, // starts with an effect, by names shared with the previous step
];
