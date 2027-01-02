//! The input lookup and a final conversion to a different coordinate system.
use wanna_split::splits::planner::{analyze, render, Style};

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
