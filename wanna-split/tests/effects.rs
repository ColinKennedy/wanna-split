//! Check updates to values from outside a range, and helpers that give nothing back.
mod common;

use common::analyze_longer;
use wanna_split::splits::planner::{render, Operation, Style};

/// Every operation in every plan.
fn operations(source: &str) -> Vec<Operation> {
    analyze_longer(source, 3)
        .into_iter()
        .flat_map(|finding| finding.plans)
        .flatten()
        .collect()
}

fn covers(source: &str, start: usize, end: usize) -> bool {
    operations(source)
        .iter()
        .any(|op| (op.start, op.end) == (start, end))
}

const TOUCH: &str = "def remove(self, name):
    if self.locked:
        raise Locked(name)
    self.repository.remove(name)
    path = join(self.location, name)
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, None)
        self.clear()
    return True
";

#[test]
fn private_steps_that_end_in_an_effect_form_one_operation() {
    let ops = operations(TOUCH);
    assert_eq!(ops.len(), 1, "{ops:?}");
    let op = &ops[0];
    assert_eq!((op.start, op.end), (5, 9));
    assert_eq!(op.inputs, ["name", "self"]);
    assert_eq!(op.hidden, ["marker", "path"]);
    assert!(op.outputs.is_empty() && !op.checks);
    assert_eq!(op.changed, ["self"]);
}

#[test]
fn an_effect_is_described_without_a_result() {
    let findings = analyze_longer(TOUCH, 1);
    let note = "This may change self in place. The caller sees that without a result.";
    for style in [Style::Caller, Style::Review, Style::Deep] {
        let text = render(&findings, style);
        assert!(text.contains("Lines 5-9: (name, self) -> call for side effects in place"));
        assert!(text.contains(note), "{text}");
        assert!(!text.contains("assign the result back"), "{text}");
    }
    assert!(!render(&findings, Style::Ranges).contains(note));

    // Nothing that the caller passed in changes, so say nothing about it.
    let quiet = TOUCH.replace("        self.clear()\n", "");
    let findings = analyze_longer(&quiet, 1);
    assert!(findings[0].plans[0][0].changed.is_empty());
    assert!(!render(&findings, Style::Review).contains("may change"));
    let report = serde_json::to_value(&findings).unwrap();
    assert!(report[0]["plans"][0][0].get("changed").is_none());
}

#[test]
fn an_arbitrary_slice_with_effects_stays_silent() {
    for source in [
        // Only one private name is handed on. This reads fine in the caller.
        TOUCH
            .replace("    marker = join(path, SUFFIX)\n", "")
            .replace("marker", "path"),
        // The caller still needs one of the names.
        TOUCH.replace("return True", "return path"),
        // The last step does not use what the others prepared.
        TOUCH
            .replace("exists(marker)", "self.ready")
            .replace("utime(marker, None)", "log(name)"),
        // Too much would have to be passed in.
        TOUCH
            .replace("(self, name)", "(self, name, suffix)")
            .replace("SUFFIX", "suffix"),
    ] {
        assert!(operations(&source).is_empty(), "{source}");
    }
}

#[test]
fn two_effects_in_a_row_are_not_joined() {
    // No private value is in use between lines 5 and 6, even though `path`
    // and `marker` appear on both sides.
    let source = "def refresh(self):
    path = self.first
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, path)
    path = self.second
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, path)
    return self.finish()
";
    assert!(!covers(source, 2, 9));
}

#[test]
fn a_check_or_log_line_on_a_private_value_belongs_to_the_result() {
    let source = |step: &str| {
        format!(
            "def load(package):
    path = join(package.root, NAME)
    {step}
    content = read(path)
    title = parse(content)['title']
    return format_heading(title)
"
        )
    };
    for step in [
        "if not exists(path):\n        raise Missing(NAME)",
        "LOGGER.debug('Reading %s', path)",
    ] {
        let text = source(step);
        let end = text.lines().count() - 1;
        let ops = operations(&text);
        let op = ops.iter().find(|op| (op.start, op.end) == (2, end));
        let op = op.unwrap_or_else(|| panic!("{text}\n{ops:?}"));
        assert_eq!(op.outputs, ["title"]);
        assert_eq!(op.hidden, ["content", "path"]);
    }
}
