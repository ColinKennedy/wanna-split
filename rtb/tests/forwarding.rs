//! Identify validation that belongs to a computed result, even without a private local.
use read_that_back::splits::planner::{analyze, render, Style};

const EXPAND: &str = include_str!("../../experiments/holdout/rez/expand-paths/source.py");

const ENCODE: &str = "def transmit(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    data = encode(pack(payload, codec))
    return publish(payload, data)
";

#[test]
fn resolves_a_relative_path_inside_the_branch_and_leaves_file_policy_visible() {
    let findings = analyze(EXPAND, 1).unwrap();
    let plan = &findings[0].plans[0];
    let ranges: Vec<_> = plan.iter().map(|op| (op.start, op.end)).collect();
    assert_eq!(ranges, [(21, 33), (41, 46)]);
    let resolve = &plan[0];
    assert_eq!(resolve.inputs, ["fallback", "path"]);
    assert_eq!(resolve.outputs, ["path"]);
    assert_eq!(resolve.forwarded, ["fallback"]);
    assert_eq!(resolve.guarded_input.as_deref(), Some("fallback"));
    assert!(!resolve.checks);
    assert!(resolve.hidden.is_empty());
}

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

#[test]
fn two_uses_break_a_tie_between_existing_candidates() {
    let source = "def label(record):
    raw = record.name
    pieces = raw.split()
    text = ' '.join(pieces)
    if record.uppercase:
        text = text.upper()
    return emit(text)
";
    let shared = source.replace("emit(text)", "emit(text, record)");
    for (input, end, forwarded) in [(source, 6, vec!["record"]), (shared.as_str(), 4, vec![])] {
        let findings = analyze(input, 1).unwrap();
        let op = &findings[0].plans[0][0];
        assert_eq!((op.start, op.end), (2, end));
        assert_eq!(op.inputs, ["record"]);
        assert_eq!(op.forwarded, forwarded);
        assert_eq!(op.hidden, ["pieces", "raw"]);
    }
}

#[test]
fn a_parameter_can_support_one_hidden_local_without_any_validation() {
    let source = "def host_name(request):
    url = request.url
    host = parse(url, request.scheme).host
    if not host:
        host = request.default_host
    return strip_port(host).lower()
";
    let findings = analyze(source, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 5));
    assert_eq!(op.outputs, ["host"]);
    assert_eq!(op.hidden, ["url"]);
    assert_eq!(op.forwarded, ["request"]);
    assert!(op.guarded_input.is_none());
    // With only two uses, looking at the URL and then the default is
    // already easy to follow in the caller.
    let brief = source.replace("url, request.scheme", "url");
    assert!(analyze(&brief, 3).unwrap().is_empty());
    for replacement in [
        "return strip_port(host, request)",
        "return strip_port(host) if request.enabled else None",
    ] {
        let outside = source.replace("return strip_port(host).lower()", replacement);
        assert!(analyze(&outside, 3).unwrap().is_empty());
    }
}

#[test]
fn a_single_lookup_or_two_setup_statements_do_not_earn_a_helper() {
    for source in [
        "def display(request):
    url = request.url
    host = parse(url).host
    if not host:
        host = DEFAULT
    return render(host)
",
        "def display(request):
    url = request.url
    host = parse(url, request.default_host)
    return render(host)
",
        "def prepare(cls):
    value = len(cls.__members__)
    member = int.__new__(cls, value)
    member._value_ = value
    member.description = describe(member)
    return member
",
    ] {
        assert!(analyze(source, 3).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn a_plain_final_store_can_return_a_replacement_without_parameter_credit() {
    let source = "def render(bounds):
    low, high = bounds
    bounds = (max(0, low), min(100, high))
    return display(bounds)
";
    let findings = analyze(source, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 3));
    assert_eq!(op.inputs, ["bounds"]);
    assert_eq!(op.outputs, ["bounds"]);
    assert_eq!(op.hidden, ["high", "low"]);
    assert!(op.forwarded.is_empty());
    for replacement in [
        "bounds += (low, high)",
        "bounds = bounds.pop(low, high)",
        "bounds = (bounds := (low, high))",
    ] {
        let changed = source.replace("bounds = (max(0, low), min(100, high))", replacement);
        assert!(analyze(&changed, 3).unwrap().is_empty(), "{changed}");
    }
}

#[test]
fn named_and_nested_intermediates_keep_the_checks_with_the_computation() {
    let named = ENCODE.replace(
        "data = encode(pack(payload, codec))",
        "packed = pack(payload, codec)\n    data = encode(packed)",
    );
    for (source, end, hidden) in [(ENCODE, 6, vec![]), (named.as_str(), 7, vec!["packed"])] {
        let findings = analyze(source, 1).unwrap();
        assert_eq!(findings.len(), 1, "{source}");
        let operation = &findings[0].plans[0][0];
        assert_eq!((operation.start, operation.end), (2, end));
        assert_eq!(operation.outputs, ["data"]);
        assert_eq!(operation.hidden, hidden);
        assert!(!operation.checks);
    }
}

fn reject_group(source: &str) {
    // Another operation elsewhere is fine. Do not attach both guards to the assignment.
    let start = source
        .lines()
        .position(|line| line.trim_start().starts_with("if not "))
        .unwrap()
        + 1;
    let end = source
        .lines()
        .position(|line| line.contains("encode(pack("))
        .unwrap()
        + 1;
    for finding in analyze(source, 3).unwrap() {
        for plan in finding.plans {
            assert!(
                !plan.iter().any(|op| op.start <= start && op.end >= end),
                "{source}\n{plan:?}"
            );
        }
    }
}

#[test]
fn a_parameter_needed_elsewhere_is_not_just_forwarded() {
    reject_group(&ENCODE.replace("publish(payload, data)", "publish(payload, data, codec)"));
}

#[test]
fn shared_container_and_error_message_alone_do_not_link_the_checks() {
    reject_group(
        &ENCODE
            .replace("not codec:", "not codec.enabled:")
            .replace("supported(codec)", "supported(codec.version)")
            .replace("pack(payload, codec)", "pack(payload, codec.encoding)"),
    );
    reject_group(
        &ENCODE
            .replace("not codec:", "not codec['enabled']:")
            .replace("supported(codec)", "supported(codec['version'])")
            .replace("pack(payload, codec)", "pack(payload, codec['encoding'])"),
    );
    reject_group(
        &ENCODE
            .replace("supported(codec)", "supported(payload)")
            .replace("'unsupported'", "codec"),
    );
}

#[test]
fn comprehension_bindings_do_not_count_as_reads_of_the_parameter() {
    for source in [
        ENCODE.replace(
            "supported(codec)",
            "all([supported(codec) for codec in payload])",
        ),
        ENCODE.replace("pack(payload, codec)", "pack([codec for codec in payload])"),
    ] {
        reject_group(&source);
    }
}

#[test]
fn an_intervening_effect_stays_outside_the_candidate() {
    reject_group(&ENCODE.replace("    data =", "    log(payload)\n    data ="));
}

#[test]
fn rebinding_does_not_license_mutating_the_input() {
    for target in ["payload +=", "payload.value ="] {
        reject_group(
            &ENCODE
                .replace("data =", target)
                .replace("publish(payload, data)", "publish(payload)"),
        );
    }
}

#[test]
fn a_late_read_cannot_become_an_eager_unbound_argument() {
    let source = ENCODE.replace(
        "def transmit(payload, codec):",
        "def transmit(ready, codec):\n    if ready:\n        payload = read()",
    );
    // Without a codec the original raises ValueError before reading payload.
    reject_group(&source);
    let caught = "def transmit(payload, codec):
    try:
        if not codec:
            raise ValueError('missing')
        if not supported(codec):
            raise ValueError('unsupported')
        data = encode(pack(payload, codec, missing))
    except UnboundLocalError:
        data = default(payload)
    missing = 'new'
    return publish(data, missing)
";
    // Without a binding in the helper this would read a global or raise NameError.
    reject_group(caught);
}

#[test]
fn a_possibly_unbound_local_can_move_along_with_its_binding() {
    // With no items, index is unbound. Its loop target and read still
    // belong to the same scope when both statements move.
    let source = "def after_marker(items):
    for index, row in enumerate(items):
        if row.startswith('*>'):
            break
    marker = index + 1
    return render(marker)
";
    let findings = analyze(source, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 5));
    assert_eq!(op.inputs, ["items"]);
    assert_eq!(op.hidden, ["index", "row"]);
}

const LABEL: &str = "def show(item):
    try:
        before = name
    except NameError:
        before = None
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return render(before, label)
";

#[test]
fn an_earlier_read_cannot_lose_its_local_binding() {
    for read in [
        "name",
        "lambda saved=name: saved",
        "[name for row in item.rows]",
        "min(row.value for row in name)",
    ] {
        // The original sees an unbound local even if a global name exists.
        let source = LABEL.replace("before = name", &format!("before = {read}"));
        for finding in analyze(&source, 10).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(!(op.start..=op.end).contains(&6), "{source}\n{op:?}");
            }
        }
    }
}

#[test]
fn reusing_a_parameter_or_iteration_name_keeps_the_later_calculation_available() {
    let loop_body = "before = None\n        for name in item.rows:\n            before = name";
    for (source, start) in [
        (LABEL.replace("show(item)", "show(item, name)"), 6),
        (
            LABEL.replace("before = name", "before = [name for name in item.rows]"),
            6,
        ),
        (LABEL.replace("before = name", loop_body), 8),
    ] {
        let findings = analyze(&source, 10).unwrap();
        let op = &findings[0].plans[0][0];
        assert_eq!((op.start, op.end), (start, start + 3), "{source}");
        assert_eq!(op.inputs, ["item"]);
        assert_eq!(op.outputs, ["label"]);
    }
}
