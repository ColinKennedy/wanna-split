//! A caller can own a report without owning every formatting decision.
use read_that_back::splits::planner::{analyze, render, Style};

const REPORT: &str = "class Inspector:
    def describe(self, window):
        rows = self.measure(window)
        if window.native:
            lines = ['native']
        else:
            lines = ['embedded']
        lines.append(f'{len(rows)} rows')
        for index, row in enumerate(rows):
            top = min(y for _, y in row)
            bottom = max(y for _, y in row)
            lines.append(f'{index}: {top}..{bottom}')

        columns = self.columns(rows)
        if columns:
            lines.append('Columns')
            for x, members in columns:
                text = ', '.join(name for name in members if name)
                lines.append(f'{x}: {text}')

        order: list
        refs: list = []
        if window.native:
            order = self.tabs(window)
        else:
            order = self.items(window)
        if order:
            lines.append('Tabs')
            named = []
            for item in order:
                key = register(item)
                if key is not None:
                    named.append((key, item.name))
            refs = [ref for ref, _ in named]
            for n, (ref, label) in enumerate(named, 1):
                lines.append(f'{n}: {ref} {label}')

        pairs = []
        for child in window.children:
            buddy = child.buddy()
            if buddy:
                pairs.append((child, buddy))
        if pairs:
            lines.append('Labels')
            for widget, target in pairs:
                identity = register(widget)
                lines.append(f'{identity}: {register(target)}')
        if window.truncated:
            lines.append('Truncated')
        return {'text': '\\n'.join(lines), 'tabs': refs, 'pairs': pairs}
";

#[test]
fn each_section_keeps_its_setup_and_its_own_effects() {
    let findings = analyze(REPORT, 3).unwrap();
    let plan = &findings[0].plans[0];
    let ranges: Vec<_> = plan.iter().map(|o| (o.start, o.end)).collect();
    assert_eq!(ranges, [(8, 12), (14, 19), (21, 36), (38, 47)], "{plan:?}");
    assert!(plan
        .iter()
        .all(|o| o.appends_to.as_deref() == Some("lines")));
    assert!(plan[0].outputs.is_empty() && plan[1].outputs.is_empty());
    assert_eq!(plan[2].outputs, ["refs"]);
    assert_eq!(plan[2].inputs, ["lines", "self", "window"]);
    assert_eq!(plan[3].outputs, ["pairs"]);
    assert!(plan.iter().all(|o| o.hidden.len() >= 2));
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        let guidance = render(&findings, style);
        assert!(guidance.contains("append to lines in place and return refs"));
        assert!(guidance.contains("append to lines in place and return pairs"));
    }
    let json = serde_json::to_value(&findings).unwrap();
    assert_eq!(json[0]["plans"][0][0]["appends_to"], "lines");
}

const SECTION: &str = "def present(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)
";

fn no_section(source: &str) {
    let findings = analyze(source, 10).unwrap();
    for op in findings.iter().flat_map(|f| f.plans.iter().flatten()) {
        assert!(op.appends_to.is_none(), "{op:?}\n{source}");
    }
}

#[test]
fn a_heading_and_its_loop_must_write_one_locally_created_list() {
    let findings = analyze(SECTION, 3).unwrap();
    // A helper that returns the complete report is also reasonable here.
    let op = findings[0]
        .plans
        .iter()
        .flatten()
        .find(|op| op.appends_to.is_some())
        .unwrap();
    assert_eq!(op.appends_to.as_deref(), Some("report"));
    assert_eq!((op.start, op.end), (4, 7));
    for change in [
        SECTION.replace("report = []", "report = pending"),
        SECTION.replace("report = []", "report = output()"),
        SECTION.replace(
            "items, pending):\n    report = []",
            "items, pending, report):",
        ),
        SECTION.replace(
            "report = []",
            "report = []\n    if pending:\n        report = pending",
        ),
        SECTION.replace("    report.append('Title')\n", ""),
        SECTION.replace("report.append(f'{index}", "report.extend(f'{index}"),
        SECTION.replace("name = item.name", "name = render(item, report)"),
        SECTION.replace(
            "name = item.name",
            "name = item.name\n        pending.append(item)",
        ),
        SECTION.replace("name = item.name", "name = item.name\n        emit(item)"),
        SECTION.replace(
            "name = item.name",
            "name = item.name\n        report.clear()",
        ),
        SECTION.replace(
            "name = item.name",
            "name = item.name\n        del pending[0]",
        ),
        SECTION.replace("name = item.name", "name = item.name\n        pending = []"),
    ] {
        no_section(&change);
    }
}

#[test]
fn an_independent_result_does_not_join_the_section() {
    let source = REPORT
        .replace(
            "columns = self.columns(rows)",
            "unrelated = fetch(window)\n        columns = self.columns(rows)",
        )
        .replace("'pairs': pairs", "'pairs': pairs, 'flags': unrelated");
    for finding in analyze(&source, 20).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.appends_to.is_none() || !op.outputs.iter().any(|s| s == "unrelated"));
        }
    }
}

#[test]
fn assigning_a_result_under_the_heading_does_not_make_it_section_data() {
    let source = "def present(items, user):
    lines = []
    lines.append('Title')
    debug(lines)
    rows = visible(items)
    expires = None
    if rows:
        lines.append('Rows')
        expires = user.next_renewal
        for index, item in enumerate(rows):
            name = item.name
            lines.append(f'{index}: {name}')
    return publish(lines, expires)
";
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(
                op.appends_to.is_none() || !op.outputs.iter().any(|s| s == "expires"),
                "{op:?}"
            );
        }
    }
}

fn after_title(change: &str) -> String {
    SECTION.replace(
        "report.append('Title')",
        &format!("report.append('Title')\n    {change}\n    debug(report)"),
    )
}

#[test]
fn a_pattern_capture_can_replace_the_list_with_an_external_sink() {
    no_section(&after_title(
        "match pending:\n        case {'sink': report}:\n            pass",
    ));
}

#[test]
fn an_import_alias_can_replace_the_list() {
    no_section(&after_title(
        "if pending:\n        from notifications import queue as report",
    ));
}

#[test]
fn an_exception_binding_hides_the_list_inside_the_handler() {
    no_section(
        "def present(items, pending):
    report = []
    report.append('Title')
    try:
        prepare(pending)
    except InvalidReport as report:
        report.append(f'{len(items)} rows')
        for index, item in enumerate(items):
            name = item.name
            report.append(f'{index}: {name}')
        return publish(report, pending)
",
    );
}

#[test]
fn a_heading_appended_to_a_previous_list_is_not_a_sibling() {
    no_section(&after_title("flush(report)\n    report = []"));
}
