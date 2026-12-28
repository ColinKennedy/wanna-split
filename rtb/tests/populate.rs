//! Keep a filtered set of updates together, without absorbing other effects.
use read_that_back::splits::planner::analyze;

const REFRESH: &str = "def refresh(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        value = records[code]
        panel.legend.insert(label(code, value))

    panel.show_totals(query)
";

#[test]
fn one_operation_looks_up_filters_and_delivers_items_to_the_panel() {
    let findings = analyze(REFRESH, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("{findings:?}");
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}");
    };
    assert_eq!((op.start, op.end), (4, 9));
    assert_eq!(op.inputs, ["panel", "query"]);
    assert_eq!(op.hidden, ["code", "records", "value"]);
    assert!(op.outputs.is_empty() && op.appends_to.is_none() && !op.checks);
}

#[test]
fn iteration_filter_and_final_call_must_use_the_lookup_and_its_items() {
    for source in [
        REFRESH.replace("sorted(records.keys())", "query"),
        REFRESH.replace("panel.omit(code)", "panel.busy()"),
        REFRESH.replace("value = records[code]", "value = query.default"),
        REFRESH.replace("label(code, value)", "label(query)"),
        REFRESH.replace(
            "value = records[code]",
            "audit(code)\n        value = records[code]",
        ),
        REFRESH.replace(
            "value = records[code]",
            "panel.reset()\n        value = records[code]",
        ),
        REFRESH.replace(
            "value = records[code]",
            "query.clear()\n        value = records[code]",
        ),
        REFRESH.replace(
            "value = records[code]",
            "query = records[code]\n        value = query",
        ),
    ] {
        for finding in analyze(&source, 10).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(!op.outputs.is_empty() || op.checks, "{op:?}\n{source}");
            }
        }
    }
}
