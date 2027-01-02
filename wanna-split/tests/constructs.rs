//! Judge each range by itself around `with`, closures, generators and frames.
//!
//! Most tests pair a range that can move with a sibling that cannot. The two
//! differ only in what makes the move unsafe.
use wanna_split::splits::planner::evidence::names::{survey, Range};

/// Get every range that may move, whether or not it would be worth it.
fn movable(source: &str) -> Vec<Range> {
    survey(source).unwrap()
}

#[track_caller]
fn assert_moves(source: &str, start: usize, end: usize) -> Range {
    let found = movable(source);
    found
        .iter()
        .find(|op| (op.start, op.end) == (start, end))
        .unwrap_or_else(|| panic!("no {start}-{end} in {found:?}\n{source}"))
        .clone()
}

/// Check that whatever takes `line` along also takes `other`.
#[track_caller]
fn assert_moves_only_with(source: &str, line: usize, other: usize) {
    for op in movable(source) {
        let lines = op.start..=op.end;
        assert!(
            !lines.contains(&line) || lines.contains(&other),
            "{op:?}\n{source}"
        );
    }
}

/// Lines 2 to 4 make a label. `ending` follows them.
fn label(ending: &str) -> String {
    format!(
        "def show(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
{ending}
"
    )
}

#[test]
fn a_nested_function_moves_only_with_the_variable_it_replaces() {
    let source = |ending: &str| {
        format!(
            "def show(item):
    count = 0
    def add(size):
        nonlocal count
        count += size
        return count
    sizes = item.sizes
    totals = [add(size) for size in sizes]
    return check(totals, {ending})
"
        )
    };
    let op = assert_moves(&source("item"), 2, 8);
    assert_eq!(op.outputs, ["totals"]);
    assert!(op.evidence.forgotten.contains(&"count".to_owned()));
    assert_moves_only_with(&source("count"), 2, 9);
}

#[test]
fn names_of_a_nested_function_are_not_names_of_its_parent() {
    // The parameter `raw` and the local `clean` only look like ours.
    let own = "    def later(raw):
        clean = raw.name
        return clean
    return later(label), lambda raw: raw";
    let op = assert_moves(&label(own), 2, 4);
    assert_eq!(op.evidence.forgotten, ["clean", "raw"]);
    assert_eq!(op.outputs, ["label"]);

    // This one is ours, so the caller needs it back.
    let ours = "    def later(raw):
        return clean
    return later(label), lambda raw: raw";
    for op in movable(&label(ours)) {
        assert!(op.end > 4 || !op.evidence.forgotten.contains(&"clean".to_owned()));
    }
}

#[test]
fn ranges_in_around_and_next_to_a_with_can_move() {
    let inside = "def show(item, lock):
    with lock:
        raw = item.code
        clean = raw.strip()
        label = clean.upper()
        return check(label)
";
    assert_moves(inside, 3, 5);
    let around = "def show(item, reader):
    path = item.path
    with reader(path) as source:
        text = source.read()
    return check(text)
";
    let op = assert_moves(around, 2, 4);
    assert_eq!(op.evidence.forgotten, ["path", "source"]);
    assert_moves(
        &label("    with item.lock:\n        return check(label)"),
        2,
        4,
    );
}
