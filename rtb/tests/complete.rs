//! Check which ranges are complete enough to compete on their evidence.
//!
//! Each test changes one line of a complete step, so only one rule can be the
//! reason that it no longer counts. Both versions can move safely.
use read_that_back::splits::planner::evidence::{facts, names};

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
const USED: &str = "    return check(item, label)";

#[test]
fn a_step_needs_an_outcome() {
    assert!(is_complete(&label(LABEL, USED), 2, 4));
    let effect = "if clean:\n        emit(clean.upper())";
    assert!(is_complete(&label(effect, "    return check(item)"), 2, 5));
    // Nothing reads the label.
    assert!(!is_complete(&label(LABEL, "    return check(item)"), 2, 4));
}

#[test]
fn plain_statements_with_only_effects_are_not_a_step() {
    let source = "def show(item):
    raw = item.code
    clean = raw.strip()
    item.name = clean.upper()
    item.size = len(clean)
    return check(item)
";
    assert!(!is_complete(source, 2, 5));
    let source = source.replace("    item.size", "    if clean:\n        item.size");
    assert!(is_complete(&source, 2, 6));
}

#[test]
fn a_try_that_is_a_whole_branch_has_to_hide_more_than_one_name() {
    let source = |key: &str| {
        format!(
            "def measure(source, size):
    if source.is_ready:
        try:
            key = source.key()
{key}        except LookupError:
            size = source.fallback
        else:
            size = lookup(key).size
    return check(size)
"
        )
    };
    assert!(!is_complete(&source(""), 3, 8));
    let more = source("            part = key.part\n            key = part.key\n");
    assert!(is_complete(&more, 3, 10));
}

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

#[test]
fn a_step_starts_with_what_only_it_uses() {
    assert!(is_complete(&label(LABEL, USED), 2, 4));
    let source = "def show(item):
    raw = item.code
    clean = raw.strip()
    first = clean.upper()
    label = first.title()
    return check(item, label)
";
    assert!(is_complete(source, 2, 5));
    // `raw` is of no use to the caller.
    assert!(!is_complete(source, 3, 5));
}

#[test]
fn a_few_named_calls_already_read_as_steps() {
    let source = "def show(item):
    raw = load(item)
    clean = strip(raw)
    label = upper(clean)
    return check(item, label)
";
    assert!(!is_complete(source, 2, 4));
    let source = source.replace("load(item)", "item.code");
    assert!(is_complete(&source, 2, 4));
}

#[test]
fn a_step_takes_at_most_three_values() {
    let source = |last: &str| {
        label(last, USED)
            .replace("item.code", "item.code[start]")
            .replace("raw.strip()", "raw.strip(end)")
    };
    assert!(is_complete(&source(LABEL), 2, 4));
    assert!(!is_complete(
        &source("label = clean.replace(mark, '')"),
        2,
        4
    ));
}

#[test]
fn three_separate_actions_are_not_one_step() {
    let two = "def show(item):
    raw = item.code
    emit(raw.strip())
    name = item.name
    if name:
        emit(name.strip())
    return check(item)
";
    assert!(is_complete(two, 2, 6));
    let three = two.replace(
        "    return",
        "    size = item.size\n    if size:\n        emit(size.real)\n    return",
    );
    assert!(!is_complete(&three, 2, 9));
}

#[test]
fn one_private_name_needs_a_longer_step() {
    let short = "def show(item):
    raw = item.code
    if raw:
        emit(raw)
        emit(raw.size)
    return check(item)
";
    assert!(!is_complete(short, 2, 5));
    let long = short.replace("    return", "        emit(raw.name)\n    return");
    assert!(is_complete(&long, 2, 6));
}
