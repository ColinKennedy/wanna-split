//! The caller retains every decision. A plan covers all corresponding bodies.
use wanna_split::splits::planner::{analyze, render, Style};

const STYLES: [Style; 5] = [
    Style::Ranges,
    Style::Caller,
    Style::Deep,
    Style::Review,
    Style::Outline,
];

const PAGES: &str = r#"def pages(stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        raw_stop, raw_category = limits()
        if stop is None:
            stop = int(raw_stop)
            if stop < 0:
                raw_stop = refresh()
                stop = int(raw_stop)
        if category is None:
            category = canonical(raw_category)
    if 0 <= stop < 5:
        # The first page has a fixed heading.
        offset = 1
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"
"#;

#[test]
fn one_conditional_lookup_returns_both_incoming_parameters() {
    let found = analyze(PAGES, 3).unwrap();
    let plans = &found[0].plans;
    assert_eq!(plans.len(), 1);
    assert_eq!(plans[0].len(), 3);
    let lookup = &plans[0][0];
    assert_eq!((lookup.start, lookup.end), (4, 11));
    assert_eq!(lookup.inputs, ["stop", "category"]);
    assert_eq!(lookup.outputs, lookup.inputs);
    assert_eq!(lookup.hidden, ["raw_category", "raw_stop"]);
    assert!(!lookup.yield_from && !lookup.returns_or_none && lookup.mutates.is_empty());
    let json = serde_json::to_value(lookup).unwrap();
    assert!(json.get("yield_from").is_none() && json.get("returns_or_none").is_none());
}

#[test]
fn delegate_entire_loop_bodies_including_the_last_alternatives() {
    let found = analyze(PAGES, 3).unwrap();
    for (op, range) in found[0].plans[0][1..].iter().zip([(14, 18), (21, 31)]) {
        assert_eq!((op.start, op.end), range);
        assert_eq!(op.inputs, ["stop", "category"]);
        assert_eq!(op.hidden, ["entries", "entry", "offset", "page"]);
        assert!(op.outputs.is_empty() && op.returns.is_none() && !op.returns_or_none);
        assert_eq!(serde_json::to_value(op).unwrap()["yield_from"], true);
    }
    for style in STYLES {
        let text = render(&found, style);
        assert!(text.contains("Keep each if test in the caller"), "{text}");
        assert!(text.contains("including leading comments"), "{text}");
        assert_eq!(
            text.matches("yield from helper(stop, category)").count(),
            2,
            "{text}"
        );
        assert!(!text.contains("call for side effects"), "{text}");
    }
}

const SHIPPING: &str = r#"def review(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        route = shipment.route
        label = shipment.serial()
        if shipment.fragile:
            if compact:
                return ()
            else:
                return None
        if shipment.urgent:
            return route, label
        elif compact:
            return route, ""
    else:
        overdue = policy.days[shipment.tracking]
        if shipment.in_transit and overdue > 0:
            shipment.priority = "follow-up"
            unit = "day" if overdue == 1 else "days"
            shipment.message = f"{overdue} {unit}"
    return None
"#;

#[test]
fn return_the_result_in_one_branch_and_update_the_original_object_in_the_other() {
    let found = analyze(SHIPPING, 3).unwrap();
    let [result, effect] = found[0].plans[0].as_slice() else {
        panic!("{found:?}")
    };
    assert_eq!((result.start, result.end), (6, 16));
    assert_eq!(result.inputs, ["shipment", "compact"]);
    assert_eq!(result.hidden, ["label", "route"]);
    assert!(result.mutates.is_empty() && result.outputs.is_empty());
    assert_eq!(
        serde_json::to_value(result).unwrap()["returns_or_none"],
        true
    );
    assert_eq!((effect.start, effect.end), (18, 22));
    assert_eq!(effect.inputs, ["shipment", "policy"]);
    assert_eq!(effect.hidden, ["overdue", "unit"]);
    assert_eq!(effect.mutates, ["shipment"]);
    assert!(!effect.returns_or_none && effect.outputs.is_empty());
    for style in STYLES {
        let text = render(&found, style);
        assert!(text.contains("return helper(shipment, compact)"), "{text}");
        assert!(text.contains("fall through to None"), "{text}");
        assert!(text.contains("Pass shipment directly"), "{text}");
        assert!(text.contains("final return None in the caller"), "{text}");
        assert!(!text.contains("yield from"), "{text}");
    }
}
