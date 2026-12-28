//! Resolve one provisional value without hiding the caller's use of the request.
use read_that_back::splits::planner::{analyze, render, Style};

const GUARDED: &str = "def install(index):
    key = DEFAULT
    for candidate in index.users():
        option = normalize(candidate)
        if option.blocked:
            return
        if option.active:
            key = option.name
    entry = index.lookup(key)
    if entry is None or not entry.valid:
        entry = index.lookup(DEFAULT)
        if entry is None or not entry.valid:
            return
    value = entry.value
    record(value)
    index.register(value)
";

#[test]
fn a_successful_result_may_itself_be_none() {
    let found = analyze(GUARDED, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 14));
    assert_eq!(op.success_flag.as_deref(), Some("ok"));
    assert_eq!(op.inputs, ["index"]);
    assert_eq!(op.outputs, ["value"]);
    for style in [Style::Ranges, Style::Review, Style::Deep] {
        let guide = render(&found, style);
        assert!(guide.contains("return immediately if not ok"));
        assert!(guide.contains("return False, None"));
        assert!(guide.contains("return True, value"));
    }
}

#[test]
fn do_not_replace_an_existing_binding_with_the_success_flag() {
    for source in [
        GUARDED.replace("value", "ok"),
        GUARDED.replace("install(index)", "install(index, ok)"),
        GUARDED.replace("record(value)", "record(ok, value)"),
    ] {
        let found = analyze(&source, 1).unwrap();
        assert_eq!(found[0].plans[0][0].success_flag.as_deref(), Some("ok_2"));
        assert!(render(&found, Style::Review).contains("if not ok_2"));
    }
}

#[test]
fn keep_valued_exits_and_unrelated_retries_out_of_the_guarded_plan() {
    for source in [
        GUARDED.replacen("return", "return candidate", 1),
        GUARDED.replace("return\n    value", "return False\n    value"),
        GUARDED.replace("lookup(key)", "lookup(index.primary)"),
        GUARDED.replace("lookup(DEFAULT)", "find(DEFAULT)"),
        GUARDED.replace("normalize(candidate)", "index.pop(candidate)"),
        GUARDED.replace("record(value)", "record(value, key)"),
        GUARDED.replace("        if option.active:\n", ""),
    ] {
        assert!(
            analyze(&source, 3)
                .unwrap()
                .iter()
                .flat_map(|f| &f.plans)
                .flatten()
                .all(|op| op.success_flag.is_none()),
            "{source}"
        );
    }
}

const DISPATCH: &str = "def dispatch(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    if not route:
        raise ValueError(destination)
    route = parse(route)

    record(destination, route)
    return send(route, payload)
";

#[test]
fn keeps_both_lookups_in_order_even_when_the_caller_still_needs_the_request() {
    let findings = analyze(DISPATCH, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("expected a route resolution in {findings:?}");
    };
    let op = &finding.plans[0][0];
    assert_eq!((op.start, op.end), (2, 11), "{op:?}");
    assert_eq!(op.inputs, ["account", "destination"]);
    assert_eq!(op.outputs, ["route"]);
    assert_eq!(op.resolved_from.as_deref(), Some("destination"));
    assert!(op.hidden.is_empty() && op.forwarded.is_empty() && !op.checks);
    let guidance = render(&findings, Style::Review);
    assert!(guidance.contains("Lines 2-11: (account, destination) -> route"));
    assert!(guidance.contains("even when an earlier attempt succeeds"));
}

#[test]
fn keep_the_resolution_in_the_branch_that_needs_it() {
    let source = "def deliver(row, request, automatic):
    if automatic:
        key = request
        try:
            key = request.unique_id
        except AttributeError:
            pass
        if key is None:
            raise InvalidKey(request)
        key = canonical(key)
        publish(key, row)
    else:
        queue(row)
";
    let findings = analyze(source, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("expected a key resolution in {findings:?}");
    };
    let op = &finding.plans[0][0];
    assert_eq!((op.start, op.end), (3, 10));
    assert_eq!(op.inputs, ["request"]);
    assert_eq!(op.outputs, ["key"]);
}

#[test]
fn keep_partial_values_visible_to_exception_handlers() {
    for handler in ["except ValueError:", "finally:"] {
        let source = format!(
            "def write(request, fallback):
    try:
        key = request
        if not key:
            key = fallback()
        if not key:
            raise ValueError()
        key = canonical(key)
        publish(key)
    {handler}
        report(key)
"
        );
        // If canonical raises, report still observes the provisional key.
        let found = analyze(&source, 3).unwrap();
        assert!(found.is_empty(), "{found:?}");
    }
}

#[test]
fn a_conditional_fallback_can_resolve_a_value_without_an_exception_handler() {
    let source = "def book(requested, calendar):
    slot = requested
    if slot is None:
        slot = calendar.first_open()
    if slot is None:
        raise Unavailable()
    slot = localize(slot)

    calendar.reserve(slot)
    return receipt(requested, slot)
";
    let findings = analyze(source, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("expected a slot resolution in {findings:?}");
    };
    let op = &finding.plans[0][0];
    assert_eq!((op.start, op.end), (2, 7), "{op:?}");
    assert_eq!(op.inputs, ["calendar", "requested"]);
    assert_eq!(op.outputs, ["slot"]);
}

fn no_resolution(source: &str) {
    let end = source
        .lines()
        .position(|s| s.starts_with("    route = parse"))
        .unwrap()
        + 1;
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            // A smaller lookup or check may still stand on its own.
            assert!(op.start > 2 || op.end < end, "{op:?}\n{source}");
        }
    }
}

#[test]
fn the_fallback_guard_and_final_conversion_must_resolve_the_same_value() {
    let (head, _) = DISPATCH.split_once("    if not destination:").unwrap();
    let (_, guard) = DISPATCH.split_once("    if not route:").unwrap();
    for source in [
        format!("{head}    if not route:{guard}"),
        // A diagnostic mentioning the route does not make this a route check.
        DISPATCH.replace(
            "if not route:\n        raise ValueError(destination)",
            "if not payload:\n        raise ValueError(route)",
        ),
        DISPATCH.replace("parse(route)", "parse(destination)"),
        DISPATCH.replace("if not destination:", "if not payload:"),
        DISPATCH.replace("route = parse(route)", "route = parse((route := payload))"),
        DISPATCH.replace(
            "    if not route:\n        raise ValueError(destination)\n",
            "",
        ),
        DISPATCH.replace(
            "    if not route:",
            "    publish(payload)\n    if not route:",
        ),
        DISPATCH.replace(
            "except AttributeError:\n        pass",
            "except AttributeError:\n        account.reset()",
        ),
        DISPATCH.replace(
            "except AttributeError:\n        pass",
            "except AttributeError:\n        raise",
        ),
    ] {
        no_resolution(&source);
    }
}

#[test]
fn resolution_does_not_own_an_independent_result_or_leave_only_a_return() {
    let two_results = DISPATCH
        .replace(
            "    if not destination:",
            "    token = account.token()\n    if not destination:",
        )
        .replace("record(destination, route)", "record(token, route)");
    no_resolution(&two_results);
    let (resolution, _) = DISPATCH.split_once("    record(").unwrap();
    no_resolution(&format!("{resolution}    return route\n"));
}
#[test]
fn a_plain_lookup_and_a_presence_check_do_not_need_another_name() {
    for (value, test) in [
        ("packages.latest(request)", "not item"),
        ("request.field", "item is None"),
        ("request.name or ''", "not item"),
        ("request.read(1)", "not item"),
    ] {
        let source = format!(
            "def run(request, options):
    item = {value}
    if {test}:
        raise Missing(request)
    trace(item)
    settings = configure(item, options)
    with apply(request, settings):
        launch()
"
        );
        assert!(analyze(&source, 10).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn a_computed_argument_or_a_check_of_the_contents_can_still_earn_a_lookup() {
    for (value, test) in [
        ("find(request['key'])", "item is None"),
        ("find(request)", "not item.valid"),
    ] {
        let source = format!(
            "def run(request):
    item = {value}
    if {test}:
        raise Missing(request)
    trace(item)
    return render(item)
"
        );
        let found = analyze(&source, 1).unwrap();
        let op = &found[0].plans[0][0];
        assert_eq!((op.start, op.end), (2, 4));
        assert_eq!(op.outputs, ["item"]);
    }
}
