//! Check which ranges are complete enough to compete on their evidence.
//!
//! Each test changes one line of a complete step, so only one rule can be the
//! reason that it no longer counts. Both versions can move safely.
use wanna_split::splits::planner::evidence::{facts, names};

#[track_caller]
fn is_complete(source: &str, start: usize, end: usize) -> bool {
    let movable = names::survey(source).unwrap();
    assert!(
        movable.iter().any(|op| (op.start, op.end) == (start, end)),
        "lines {start}-{end} cannot move\n{source}"
    );
    let found = facts::survey(source).unwrap().ranges;
    found.iter().any(|op| (op.start, op.end) == (start, end))
}

/// Lines 2 to 4 make a label, and `ending` follows them.
fn label(last: &str, ending: &str) -> String {
    format!(
        "def show(item, start, end, mark):
    raw = item.code
    clean = raw.strip()
    {last}
{ending}
"
    )
}

const LABEL: &str = "label = clean.upper()";
#[test]
fn a_step_ends_with_the_final_name_of_its_result() {
    let source = |value: &str| {
        label(
            LABEL,
            &format!("    title = {value}\n    return check(item, title)"),
        )
    };
    assert!(is_complete(&source("label[:9]"), 2, 4));
    assert!(!is_complete(&source("label"), 2, 4));
    assert!(is_complete(&source("label"), 2, 5));
}
