//! A branch can choose a private ingredient for a result the caller reuses.
use read_that_back::splits::planner::{analyze, Operation};

const MESSAGE: &str = "def notify(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]
";

fn operations(source: &str) -> Vec<Operation> {
    analyze(source, 10)
        .unwrap()
        .into_iter()
        .flat_map(|f| f.plans)
        .flatten()
        .collect()
}

#[test]
fn finish_a_choice_before_its_result_is_used_in_two_statements() {
    let findings = analyze(MESSAGE, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (4, 8));
    assert_eq!(op.inputs, ["problems"]);
    assert_eq!(op.hidden, ["prefix"]);
    assert_eq!(op.outputs, ["caption"]);
    assert!(op.mutates.is_empty());
}

#[test]
fn the_same_rule_applies_inside_a_loop_with_non_text_values() {
    let source = "def place(grid, rows, scale):
    for row in rows:
        if row.inverted:
            offset = -1
        else:
            offset = 1
        position = offset * scale
        record(position)
        grid.add(row, position)
    return grid
";
    let found = analyze(source, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (3, 7));
    assert_eq!(op.inputs, ["row", "scale"]);
    assert_eq!(op.outputs, ["position"]);
}

#[test]
fn a_forwarded_or_overwritten_result_does_not_have_two_consumers() {
    for source in [
        MESSAGE.replace("caption = prefix + ' rejected'", "caption = prefix"),
        MESSAGE.replace("caption, details", "details"),
        MESSAGE.replace(
            "number = find_row",
            "caption = fallback()\n    number = find_row",
        ),
        MESSAGE.replace(
            "number = find_row",
            "del caption\n    caption = fallback()\n    number = find_row",
        ),
        MESSAGE.replace("prefix + ' rejected'", "display(problems)"),
        MESSAGE.replace("details = [caption", "details = [prefix, caption"),
        MESSAGE.replace("else:", "elif problems:"),
        MESSAGE.replace("    else:", "        announce()\n    else:"),
        MESSAGE.replace("    caption =", "    audit()\n    caption ="),
    ] {
        assert!(
            operations(&source)
                .iter()
                .all(|op| op.start != 4 || op.outputs != ["caption"]),
            "{source}"
        );
    }
}

#[test]
fn an_intervening_constructor_stays_between_the_two_lookups() {
    for call in ["make_code()", "build(target)", "maybe_raise()"] {
        let source = MESSAGE.replace("make_code()", call);
        // It is unsafe to assume the call is pure or cannot raise. A
        // single-location result must never jump across it or swallow it.
        for op in operations(&source) {
            assert!(
                op.start > 10 || op.end < 12 || op.outputs != ["location"],
                "{op:?}"
            );
        }
    }
}
