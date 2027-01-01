//! Resolve one provisional value without hiding the caller's use of the request.
use wanna_split::splits::planner::{analyze, render, Style};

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
