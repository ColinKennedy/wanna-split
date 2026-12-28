//! Keep the default and the failure policy together when selecting a record.
use read_that_back::splits::planner::analyze;

const ROUTE: &str = r#"def send(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)
"#;

#[test]
fn select_from_a_field_or_a_fallible_lookup_without_moving_the_caller() {
    for source in [
        ROUTE.to_owned(),
        ROUTE
            .replace("None", "0")
            .replace("request.direct", "1")
            .replace("request.recent", "2")
            .replace("except IndexError:", "except:"),
    ] {
        let found = analyze(&source, 1).unwrap();
        let [finding] = found.as_slice() else {
            panic!("{source}\n{found:?}")
        };
        let [op] = finding.plans[0].as_slice() else {
            panic!("{finding:?}")
        };
        assert_eq!((op.start, op.end), (2, 9));
        assert_eq!(op.inputs, ["request"]);
        assert_eq!(op.outputs, ["recipient"]);
        assert!(op.hidden.is_empty() && !op.checks && op.returns.is_none());
    }
}

#[test]
fn avoid_unrelated_choices_observable_handlers_and_empty_wrappers() {
    for (old, new) in [
        ("recipient = None", "recipient = load()"),
        ("request.direct", "request.recent"),
        ("elif request.mode", "elif request.priority"),
        ("request.contact", "DEFAULT"),
        ("request.history.contacts()[-1]", "DEFAULT"),
        ("request.history.contacts()[-1]", "request.contact"),
        ("recipient = request.history", "another = request.history"),
        ("pass", "log(request)"),
        ("pass", "raise"),
        ("pass", "pass\n        finally:\n            log()"),
        (
            "record(request, recipient)\n    return deliver(recipient)",
            "return recipient",
        ),
    ] {
        let source = ROUTE.replace(old, new);
        for finding in analyze(&source, 10).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(op.start != 2 || op.end < 9, "{source}\n{op:?}");
            }
        }
    }
}
