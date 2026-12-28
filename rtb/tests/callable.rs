use read_that_back::splits::planner::analyze;

const CHOICE: &str = "def chain(*parts):
    expanded = any(isinstance(p, Wrapper) for p in parts)
    if expanded:
        def invoke(value, context):
            for part in parts:
                value = part(value, context)
            return value
    else:
        def invoke(value):
            for part in parts:
                value = part(value)
            return value

    if not parts:
        unknown = Marker('unknown')
        invoke.details.update({'input': unknown, 'output': unknown})
    else:
        start = describe(parts[0]).input()
        if start:
            invoke.details['input'] = start
        final = parts[-1]
        if LEGACY and isinstance(final, Wrapper):
            final = final.child
        end = describe(final).output()
        if end:
            invoke.details['output'] = end

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke
";

#[test]
fn configure_a_selected_callable_without_moving_the_closures() {
    for source in [
        CHOICE.to_owned(),
        CHOICE
            .replace("any(", "all(")
            .replace(".details", ".metadata"),
    ] {
        let mut findings = analyze(&source, 3).unwrap();
        assert_eq!(findings.len(), 1);
        let mut plan = findings.remove(0).plans.remove(0);
        assert_eq!(plan.len(), 1);
        let op = plan.remove(0);
        assert_eq!((op.start, op.end), (14, 26));
        assert_eq!(op.inputs, ["invoke", "parts"]);
        assert_eq!(op.mutates, ["invoke"]);
        assert_eq!(op.hidden, ["end", "final", "start", "unknown"]);
        assert!(op.outputs.is_empty() && !op.checks && op.appends_to.is_none());
    }
}

fn no_configuration(source: &str) {
    for finding in analyze(source, 3).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.mutates.is_empty(), "{op:?}\n{source}");
        }
    }
}

#[test]
fn the_same_selector_and_source_bind_both_closures() {
    for source in [
        format!("any = deferred\n{CHOICE}"),
        format!("isinstance = deferred\n{CHOICE}"),
        CHOICE.replace("any(", "defer("),
        CHOICE.replace("for p in parts)", "for p in parts if p)"),
        CHOICE.replace("isinstance(p, Wrapper)", "isinstance(p, parts)"),
        CHOICE.replace(
            "isinstance(p, Wrapper) for p",
            "isinstance(isinstance, Wrapper) for isinstance",
        ),
        CHOICE.replace("for part in parts", "for part in others"),
        CHOICE.replace("def invoke(value):", "def other(value):"),
        CHOICE.replace(
            "def invoke(value):",
            "@decorate\n        def invoke(value):",
        ),
        CHOICE.replace("return value", "return value, end"),
        CHOICE.replace("return Wrapper(invoke", "return Wrapper(start"),
        CHOICE.replace("return invoke", "return other"),
    ] {
        no_configuration(&source);
    }
}

#[test]
fn both_arms_only_fill_the_same_mapping_keys() {
    for source in [
        CHOICE.replace("invoke.details['input']", "invoke.other['input']"),
        CHOICE.replace("invoke.details['input']", "other.details['input']"),
        CHOICE.replace("['output']", "['extra']"),
        CHOICE.replace("parts[0]", "parts.pop()"),
        CHOICE.replace("parts[0]", "(saved := parts[0])"),
        CHOICE.replace("parts[0]", "other"),
        CHOICE.replace(
            "final = parts[-1]",
            "discarded = read(parts)\n        final = parts[-1]",
        ),
        CHOICE.replace("final = final.child", "parts = final.child"),
        CHOICE.replace("if start:", "if invoke:"),
        CHOICE.replace("if end:", "if end:\n            log(end)"),
        CHOICE.replace("Marker('unknown')", "Marker(parts.clear())"),
        CHOICE.replace("Marker('unknown')", "invoke('unknown')"),
    ] {
        no_configuration(&source);
    }
}

#[test]
fn an_unrelated_type_test_still_blocks_an_ordinary_helper() {
    let source = "def transform(parts):
    selected = any(isinstance(piece, Node) for piece in parts)
    raw = parts.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(selected, label)
";
    let plain = source.replace(
        "any(isinstance(piece, Node) for piece in parts)",
        "test(parts)",
    );
    assert!(!analyze(&plain, 3).unwrap().is_empty());
    assert!(analyze(source, 3).unwrap().is_empty());
}
