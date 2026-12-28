//! The input lookup and a final conversion to a different coordinate system.
use read_that_back::splits::planner::{analyze, render, Style};

const RANGE: &str = "def highlights(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]
";

#[test]
fn convert_the_success_and_empty_result_together_after_the_lookup() {
    let found = analyze(RANGE, 1).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}");
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}");
    };
    assert_eq!((op.start, op.end), (4, 10));
    assert_eq!(op.hidden, ["missing"]);
    assert_eq!(op.inputs, ["span"]);
    assert!(op.outputs.is_empty() && op.returns.is_none());
    assert_eq!(serde_json::to_value(op).unwrap()["converts"], "span");
    assert!(render(&found, Style::Ranges).contains("return helper(span)"));
}

#[test]
fn a_different_sentinel_and_offset_can_produce_tuple_records() {
    let source = "def corners(image):
    bounds = detect(image)
    absent = bounds is None
    if absent:
        return ()
    return (('left', bounds[2] - 5), ('right', bounds[3] - 5))
";
    let found = analyze(source, 1).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}");
    };
    let op = &finding.plans[0][0];
    assert_eq!((op.start, op.end), (3, 6));
    assert_eq!(op.converts.as_deref(), Some("bounds"));
}

fn no_conversion(source: &str) {
    for finding in analyze(source, 5).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.converts.is_none(), "{op:?}\n{source}");
        }
    }
}

#[test]
fn a_single_projection_or_a_plain_return_does_not_need_a_converter() {
    let (before, _) = RANGE.split_once("    return [\n").unwrap();
    for value in [
        "span",
        "[span[0] + 1, span[1] + 1]",
        "[[0, span[0] + 1]]",
        "[[0, span[0]], [1, span[1]]]",
        "[[0, span[0] + 1], [1, span[0] + 1]]",
        "[[0, span[0] + 1], [1, span[1] + 0]]",
        "[[0, span[0] + 1], [1, text[1] + 1]]",
        "[[0, span[0] + 1], [1, span[1] + 1, tick()]]",
    ] {
        no_conversion(&format!("{before}    return {value}\n"));
    }
}

#[test]
fn enforce_the_input_and_keep_unrelated_operations_visible() {
    for source in [
        RANGE.replace("span == (-1, -1)", "text == ''"),
        RANGE.replace("(-1, -1)", "(sentinel(), -1)"),
        RANGE.replace("if missing:", "if check(missing):"),
        RANGE.replace("return []", "return fallback()"),
        RANGE.replace("return []", "return [DEFAULT]"),
        RANGE.replace("span[0]", "span[position()]"),
        RANGE.replace("span[0] + 1", "adapt(span[0]) + 1"),
        RANGE.replace("span[1] + 1", "span[1] + offset()"),
        RANGE.replace("span[1]", "OTHER[1]"),
        RANGE.replace("search(text)", "text"),
        RANGE.replace(
            "text = read(document)",
            "missing = unavailable(document)\n    text = read(document, missing)",
        ),
    ] {
        no_conversion(&source);
    }
}
