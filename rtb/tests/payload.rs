//! A value used to build several related fields can disappear into the encoder.
use read_that_back::splits::planner::analyze;

const REPORT: &str = r#"def publish(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = max(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    destination.write(message)
    destination.flush()
"#;

#[test]
fn leave_the_guard_and_delivery_in_the_caller() {
    for source in [
        REPORT
            .replace("message = encode", "message: str = encode")
            .replace("}).replace(\"<\", \"&lt;\")", "}, compact=True)"),
        REPORT.to_owned(),
        REPORT.replace("max(item.score", "rank(item.score").replace(
            "    destination.write(message)",
            "    with monitor():\n        destination.write(message)",
        ),
    ] {
        let findings = analyze(&source, 1).unwrap();
        let [finding] = findings.as_slice() else {
            panic!("{source}\n{findings:?}")
        };
        let [op] = finding.plans[0].as_slice() else {
            panic!("{finding:?}")
        };
        assert_eq!((op.start, op.end), (4, 11));
        assert_eq!(op.inputs, ["items", "metadata"]);
        assert_eq!(op.hidden, ["peak"]);
        assert_eq!(op.outputs, ["message"]);
        assert!(op.returns.is_none() && op.children.is_empty());
    }
}

#[test]
fn the_derived_value_must_be_private_and_feed_both_fields() {
    for (old, new) in [
        ("normalize(items, peak)", "normalize(items, metadata)"),
        ("normalize(items, peak)", "normalize(metadata, peak)"),
        ("\"peak\": peak", "\"peak\": metadata"),
        ("destination.flush()", "destination.log(peak)"),
        ("max(item.score", "rank(item.score * metadata.factor"),
        (
            "item.score for item in items)",
            "item.score for item in metadata)",
        ),
    ] {
        let source = REPORT.replace(old, new);
        for finding in analyze(&source, 5).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert_ne!((op.start, op.end), (4, 11), "{source}\n{op:?}");
            }
        }
    }
}

#[test]
fn leave_simple_pairs_and_unrelated_producers_inline() {
    for change in [
        "encode(peak)",
        "encode({'peak': peak})",
        "encode({'peak': peak, 'scaled': normalize(items, peak)})",
        "{'peak': peak, 'scaled': normalize(items, peak), 'data': [x.score for x in items]}",
        "encode({'peak': peak, 'scaled': compute(), 'data': [x.score for x in items]})",
        "encode({'peak': peak, 'scaled': normalize(items, peak), 'data': [x.score for x in metadata]})",
        "encode({'peak': peak, 'scaled': normalize(items, peak), 'data': [x for x in items]})",
    ] {
        let source = format!("def publish(items, destination, metadata):\n    peak = max(item.score for item in items)\n    message = {change}\n    destination.write(message)\n");
        let findings = analyze(&source, 1).unwrap();
        assert!(findings.is_empty(), "{source}\n{findings:?}");
    }
}
