//! Check the split planner without calling a model.
use wanna_split::splits::planner::{analyze, render, Operation, Style};

const SHIPPING: &str = include_str!("../../experiments/cases/shipping/source.py");

fn ranges(operations: &[Operation]) -> Vec<(usize, usize)> {
    operations.iter().map(|op| (op.start, op.end)).collect()
}

#[test]
fn deeper_display_reveals_the_inner_weight_sum() {
    let findings = analyze(SHIPPING, 1).unwrap();
    let weight = &findings[0].plans[0][1];
    let sum = weight
        .children
        .iter()
        .find(|op| op.outputs == ["grams"])
        .unwrap();
    assert_eq!((sum.start, sum.end), (11, 15));
    assert_eq!(sum.inputs, ["order"]);
    assert!(sum.hidden.iter().all(|name| weight.hidden.contains(name)));
    assert!(!render(&findings, Style::Caller).contains("Lines 11-15"));
    assert!(render(&findings, Style::Deep).contains("Lines 11-15"));
}

#[test]
fn alternatives_keep_the_best_plan_first_and_each_plan_disjoint() {
    let first = analyze(SHIPPING, 1).unwrap();
    assert_eq!(first[0].plans.len(), 1);
    let alternatives = analyze(SHIPPING, 3).unwrap();
    let plans = &alternatives[0].plans;
    assert!((2..=3).contains(&plans.len()));
    assert_eq!(ranges(&first[0].plans[0]), ranges(&plans[0]));
    for (index, plan) in plans.iter().enumerate() {
        assert!(plan.windows(2).all(|pair| pair[0].end < pair[1].start));
        assert!(plans[..index]
            .iter()
            .all(|other| ranges(other) != ranges(plan)));
    }
    assert!(render(&alternatives, Style::Ranges).contains("Choose at most one plan"));
}

#[test]
fn repeated_declarations_do_not_become_helpers() {
    let src = "def configure(parser):
    parser.add_argument('--output')
    parser.add_argument('--mode')
    parser.add_argument('--color')
    return parser
";
    let findings = analyze(src, 3).unwrap();
    assert!(findings.is_empty());
    assert!(render(&findings, Style::Deep).is_empty());
}

#[test]
fn deep_guidance_keeps_the_handoff_inside_the_outer_operation() {
    let source = include_str!("../../experiments/cases/links/source.py");
    let findings = analyze(source, 1).unwrap();
    let deep = render(&findings, Style::Deep);
    assert!(deep.contains("outer operation first"));
    assert!(deep.contains("skip a parent, skip its children"));
    let (caller, inner) = deep
        .split_once("Inside the private helper for lines 5-21 only")
        .unwrap();
    assert!(caller.contains("Calls in get_missing_intersphinx_mappings"));
    assert!(!caller.contains("-> packages"));
    assert!(inner.contains("Keep packages in this helper."));
    assert!(deep.contains("\nWS201 Lines 5-21: (package) -> links\n"));
    assert!(deep.contains("\n  WS201 Lines 5-12: (package) -> packages\n"));
    assert!(deep.contains("\n  WS201 Lines 13-20: (packages) -> output\n"));
    assert!(!render(&findings, Style::Review).contains("-> packages"));
}
