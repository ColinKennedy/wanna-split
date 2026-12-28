//! Resolve one provisional value without hiding the caller's use of the request.
use read_that_back::splits::planner::{analyze, render, Style};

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
