//! Check the boundary between preparing records and dispatching batches.
use wanna_split::splits::planner::{analyze, render, Operation, Style};

fn assert_delivery(op: &Operation, inputs: [&str; 4], locals: [&str; 2]) {
    assert!(op.outputs.is_empty() && !op.checks, "{op:?}");
    assert_eq!(op.inputs.len(), 4);
    for name in inputs {
        assert!(
            op.inputs.iter().any(|s| s == name),
            "Missing {name} in {op:?}"
        );
    }
    for name in locals {
        assert!(
            op.hidden.iter().any(|s| s == name),
            "Missing {name} in {op:?}"
        );
    }
}

#[test]
fn alerts_keep_the_empty_guard_and_count_in_the_caller() {
    let source = include_str!("../../experiments/cases/alerts/source.py");
    let findings = analyze(source, 1).unwrap();
    let plan = &findings[0].plans[0];
    assert_eq!(plan.len(), 3, "{plan:?}");
    assert_eq!(plan[0].outputs, ["endpoint"]);
    assert_eq!(plan[1].outputs, ["lines"]);
    assert!(plan[1].end < 21);
    let delivery = &plan[2];
    assert_eq!((delivery.start, delivery.end), (23, 26));
    assert_eq!(delivery.hidden, ["chunk", "limit", "start"]);
    assert_delivery(
        delivery,
        ["endpoint", "lines", "config", "send"],
        ["start", "chunk"],
    );
    for style in [Style::Review, Style::Deep] {
        let message = render(&findings, style);
        assert!(message.contains(
            "Lines 23-26: (config, endpoint, lines, send) -> call for side effects in place"
        ));
    }
}
