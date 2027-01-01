//! Identify validation that belongs to a computed result, even without a private local.
use wanna_split::splits::planner::{analyze, render, Style};

const EXPAND: &str = include_str!("../../experiments/holdout/rez/expand-paths/source.py");

#[test]
fn distinguishes_parameters_from_private_names_in_editor_guidance() {
    let findings = analyze(EXPAND, 1).unwrap();
    let report = serde_json::to_value(&findings).unwrap();
    let resolve = &report[0]["plans"][0][0];
    assert_eq!(resolve["guarded_input"], "fallback");
    assert_eq!(resolve["forwarded"], serde_json::json!(["fallback"]));
    assert_eq!(resolve["hidden"], serde_json::json!([]));
    for style in [Style::Caller, Style::Review, Style::Deep, Style::Outline] {
        let text = render(&findings, style);
        assert!(text.contains("Keep the checks on fallback"), "{text}");
        assert!(text.contains("assign the result back to path"), "{text}");
        assert!(!text.contains("Keep internal: fallback"));
    }
    let concise = render(&findings, Style::Ranges);
    assert!(concise.contains("Lines 21-33: (fallback, path) -> path"));
    assert!(!concise.contains("Keep the checks"));
}
