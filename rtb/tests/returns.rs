//! Ranges that finish the caller, and single statements that compute one value.
mod common;

use common::analyze_longer;
use read_that_back::splits::planner::evidence::names::survey;
use read_that_back::splits::planner::{render, Operation, Style};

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

fn operations(source: &str) -> Vec<Operation> {
    analyze_longer(source, 1)
        .into_iter()
        .flat_map(|finding| finding.plans.into_iter().next().unwrap())
        .collect()
}

/// List the ranges which end the caller, in any of the alternatives.
fn finishing(source: &str) -> Vec<(usize, usize)> {
    analyze_longer(source, 5)
        .iter()
        .flat_map(|finding| finding.plans.iter().flatten())
        .filter(|op| op.returns_branch)
        .map(|op| (op.start, op.end))
        .collect()
}

fn can_finish(source: &str, start: usize, end: usize) -> bool {
    survey(source)
        .unwrap()
        .iter()
        .any(|range| range.finishes && (range.start, range.end) == (start, end))
}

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

#[test]
fn a_path_that_carries_on_keeps_the_branch_in_the_caller() {
    // The last statement can be skipped, so the caller would stop too early.
    let skipped = REPORT.replace(
        "return Report(problems, lines, text)",
        "if text:\n            return Report(problems, lines, text)",
    );
    assert!(finishing(&skipped).is_empty());
    let turn = "def first(records, limit):
    while records:
        record = records.pop()
        fields = record.split(limit)
        name = fields[0]
        if name:
            return name.strip()
    return limit
";
    assert!(finishing(turn).is_empty());
}

#[test]
fn a_branch_in_a_loop_can_finish_the_caller() {
    let source = "def first(records):
    for record in records:
        if record.ready:
            fields = record.text.split()
            name = fields[0]
            label = name.strip()
            return label.upper()
        record.refresh()
    return ''
";
    assert_eq!(finishing(source), [(4, 7)]);
}

#[test]
fn a_bare_return_or_the_end_of_the_function_is_not_an_answer() {
    for ending in ["emit(text)\n        return", "return None"] {
        let source = REPORT.replace("return Report(problems, lines, text)", ending);
        assert!(finishing(&source).is_empty(), "{source}");
    }
    let end = "def show(package, options):
    package.refresh()
    if options.failed:
        problems = find_problems(package)
        text = describe(problems)
        if options.quiet:
            return
        emit(text)
";
    assert!(finishing(end).is_empty());
}

#[test]
fn the_rest_of_a_function_stays_in_the_caller() {
    let source = "def report(package):
    package.refresh()
    audit(package)
    problems = find_problems(package)
    lines = [describe(problem) for problem in problems]
    text = '\\n'.join(lines)
    return text.strip()
";
    assert!(finishing(source).is_empty());
}

/// Put the branch in a `try` with these last lines.
fn guarded(ending: &str) -> String {
    format!(
        "def load(path, options):
    title = path.name
    try:
        if options.fast:
            document = parse(path)
            title = document['title']
            label = title.strip()
            return label.upper()
        path.refresh()
{ending}
    return path.name
"
    )
}

#[test]
fn an_enclosing_try_only_matters_if_it_reads_what_moved() {
    for ending in [
        "    finally:\n        path.close()",
        "    except KeyError:\n        path.close()",
    ] {
        assert_eq!(finishing(&guarded(ending)), [(5, 8)], "{ending}");
    }
    for ending in [
        "    finally:\n        path.close(title)",
        "    except KeyError:\n        path.close(title)",
    ] {
        assert!(finishing(&guarded(ending)).is_empty(), "{ending}");
    }
}

#[test]
fn deleting_a_name_that_a_finally_reads_blocks_the_move() {
    let source = |line: &str| {
        guarded("    finally:\n        path.close(title)").replace(
            "            title = document['title']\n            label = title.strip()\n",
            &format!("            label = document[title]\n            {line}\n"),
        )
    };
    assert!(can_finish(&source("emit(title)"), 5, 8));
    assert!(!can_finish(&source("del title"), 5, 8));
}

#[test]
fn a_finally_that_can_resume_an_error_keeps_its_statements() {
    // Falling off the end raises the original error again. A `return` hides it.
    let source = "def close(path, options):
    try:
        path.refresh()
    finally:
        document = parse(path)
        title = document['title']
        label = title.strip()
        if label:
            return label.upper()
";
    assert!(finishing(source).is_empty());
    let always = format!("{source}        return ''\n");
    assert_eq!(finishing(&always), [(5, 10)]);
}

const SEARCH: &str = "def find_root(package, default):
    package.refresh()
    for entry in package.entries:
        path = entry.path
        parts = path.split('/')
        name = parts[-1]
        if name == package.name:
            root = path
            break
    else:
        root = default
    audit(package)
    return root.strip()
";

#[test]
fn a_search_with_one_result_is_a_complete_operation() {
    let plan = operations(SEARCH);
    assert_eq!(plan.len(), 1, "{plan:?}");
    assert_eq!((plan[0].start, plan[0].end), (3, 11));
    assert_eq!(plan[0].inputs, ["default", "package"]);
    assert_eq!(plan[0].outputs, ["root"]);
    assert_eq!(plan[0].hidden, ["entry", "name", "parts", "path"]);
    assert!(!plan[0].returns_branch);
}

#[test]
fn a_widely_connected_statement_stays_inline() {
    let wide = SEARCH
        .replace("(package, default)", "(package, default, offset, mark)")
        .replace("split('/')", "split(mark)")
        .replace("parts[-1]", "parts[offset]");
    let two = SEARCH.replace("root.strip()", "root.strip(name)");
    for source in [wide, two] {
        assert!(analyze_longer(&source, 3).is_empty(), "{source}");
    }
}
