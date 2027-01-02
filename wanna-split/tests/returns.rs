//! Ranges that finish the caller, and single statements that compute one value.
mod common;

use common::analyze_longer;
use wanna_split::splits::planner::{render, Style};

/// A branch with its own answer, followed by more work in the caller.
const REPORT: &str = "def report(package, options):
    if options.failed:
        problems = find_problems(package)
        lines = [describe(problem) for problem in problems]
        text = '\\n'.join(lines)
        return Report(problems, lines, text)
    package.refresh()
    return package.summary
";

#[test]
fn a_branch_that_answers_the_caller_is_returned_from_it() {
    let findings = analyze_longer(REPORT, 1);
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (3, 6));
    assert_eq!(op.inputs, ["package"]);
    assert!(op.outputs.is_empty() && !op.checks);
    assert!(op.returns_branch);
    let report = serde_json::to_value(&findings).unwrap();
    assert_eq!(report[0]["plans"][0][0]["returns_branch"], true);
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        let text = render(&findings, style);
        assert!(text.contains("Lines 3-6: (package) -> return helper(package) in the caller"));
        assert!(!text.contains("side effects"), "{text}");
    }
}

#[test]
fn other_helpers_do_not_mention_how_the_caller_returns() {
    let source = "def load(package):
    path = package.manifest
    document = parse(path.read_text())
    title = document['title']
    return format_heading(title)
";
    let findings = analyze_longer(source, 1);
    let report = serde_json::to_value(&findings).unwrap();
    assert!(report[0]["plans"][0][0].get("returns_branch").is_none());
}
