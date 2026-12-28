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

#[test]
fn no_delegation_for_other_suspensions_control_flow_or_writes() {
    for (old, new) in [
        ("def pages", "async def pages"),
        ("yield page, entry", "next_page = yield page, entry"),
        ("yield page, entry", "yield from entry"),
        (
            "yield page, entry",
            "yield page, entry\n                return",
        ),
        (
            "yield page, entry",
            "yield page, entry\n                break",
        ),
        (
            "yield page, entry",
            "yield page, entry\n                category = entry",
        ),
        (
            "yield page, entry",
            "yield page, entry\n                entry.seen = True",
        ),
        ("yield page, entry", "yield page, (last := entry)"),
        ("yield page, entry", "yield page, entry, locals()"),
        ("yield page, entry", "yield page, pages(entry)"),
        ("offset = 2", "offset = 2\n        yield offset"),
        ("if stop >= 5:", "elif stop >= 5:"),
    ] {
        let source = PAGES.replace(old, new);
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn the_probe_and_all_loops_need_independent_bindings() {
    for source in [
        PAGES.replace("canonical(raw_category)", "canonical(raw_stop)"),
        PAGES.replace(
            "canonical(raw_category)",
            "canonical(raw_category, raw_stop)",
        ),
        PAGES.replace("if stop >= 5:", "if stop >= page:"),
        PAGES.replace("offset = 2", "offset = page + 2"),
        PAGES.replace("offset = 2", "offset = raw_stop"),
        PAGES.replace("raw_stop = refresh()", "category = refresh()"),
        PAGES.split("    if stop >= 5:").next().unwrap().to_owned(),
        format!("{PAGES}    finish()\n"),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn a_helper_cannot_read_a_type_parameter_as_a_global() {
    let generic = PAGES.replace("def pages(", "def pages[T](");
    assert_eq!(analyze(&generic, 1).unwrap().len(), 1);
    let probe = generic.replace("canonical(raw_category)", "(T, raw_category)");
    assert!(analyze(&probe, 1).unwrap().is_empty());

    let method = PAGES
        .replace("def pages(", "def pages(self, ")
        .replace("yield page, entry", "yield page, entry, T")
        .replace('\n', "\n    ");
    let class = format!("class Pages[T]:\n    {method}");
    assert!(analyze(&class, 1).unwrap().is_empty());
}

#[test]
fn a_comprehension_target_may_write_to_another_argument() {
    let source = PAGES.replace("def pages(", "def pages(stats, ");
    for target in ["stats.last", "stats[0]", "first, stats.last"] {
        let sample = source.replace(
            "yield page, entry",
            &format!("yield page, entry, [entry for {target} in ((page, entry),)]"),
        );
        assert!(analyze(&sample, 1).unwrap().is_empty(), "{sample}");
    }
    let local = source.replace(
        "yield page, entry",
        "yield page, entry, [value for [key, value] in ((page, entry),)]",
    );
    assert_eq!(analyze(&local, 1).unwrap().len(), 1);
}

#[test]
fn a_yielded_value_can_hide_a_change_to_an_input() {
    let source = PAGES.replace("yield page, entry", "yield page, entry, category.pop()");
    assert!(analyze(&source, 1).unwrap().is_empty());
}

#[test]
fn only_delegated_generator_bodies_can_include_yields() {
    let unrelated = r#"def stream(path):
    text = path.read_text()
    records = text.splitlines()
    entries = parse(records)
    if entries:
        yield entries
"#;
    assert!(analyze(unrelated, 3).unwrap().is_empty());

    let findings = analyze(PAGES, 3).unwrap();
    for op in findings[0].plans.iter().flatten() {
        let contains_yield = PAGES
            .lines()
            .take(op.end)
            .skip(op.start - 1)
            .any(|line| line.trim_start().starts_with("yield "));
        assert_eq!(op.yield_from, contains_yield, "{op:?}");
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

fn no_dispatch(source: &str) {
    for finding in analyze(source, 3).unwrap() {
        for plan in finding.plans {
            assert!(
                plan.iter()
                    .all(|op| !op.returns_or_none && op.mutates.is_empty()),
                "{plan:?}\n{source}"
            );
        }
    }
}

#[test]
fn a_different_fallback_or_further_work_cannot_be_skipped() {
    let prefix = SHIPPING.strip_suffix("    return None\n").unwrap();
    for suffix in [
        "    return shipment\n",
        "    return finish()\n",
        "    log(shipment)\n    return None\n",
        "    if compact:\n        return None\n",
    ] {
        no_dispatch(&format!("{prefix}{suffix}"));
    }
}

#[test]
fn a_replacement_object_does_not_mutate_the_original_receiver() {
    let source = SHIPPING
        .replace("overdue = policy.days", "shipment = policy.replacements")
        .replace(
            "if shipment.in_transit and overdue > 0:",
            "if shipment.in_transit:\n            overdue = shipment.days",
        )
        .replace("if overdue == 1", "if shipment.days == 1");
    no_dispatch(&source);
}

#[test]
fn unrelated_effects_unsafe_bindings_and_incomplete_alternatives_stay_inline() {
    for (old, new) in [
        ("shipment.message =", "policy.message ="),
        ("shipment.priority =", "shipment.message ="),
        ("shipment.message =", "return"),
        ("shipment.serial()", "review(shipment, policy)"),
        ("shipment.serial()", "locals()"),
        ("shipment.serial()", "shipment.labels.pop()"),
        (
            "policy.days[shipment.tracking]",
            "policy.pop(shipment.tracking)",
        ),
        (
            "return route, label",
            "return route, label, shipment.queue.popleft()",
        ),
        ("if shipment.urgent:", "if (seen := shipment.urgent):"),
        (
            "if shipment.urgent:",
            "shipment.priority = 1\n        if shipment.urgent:",
        ),
        (
            "if shipment.is_partial:",
            "label = 'initial'\n    if shipment.is_partial:",
        ),
        (
            "compact = policy",
            "if shipment.tracked:\n        compact = policy",
        ),
        (
            "    else:\n        overdue",
            "    elif shipment.ready:\n        overdue",
        ),
        ("route = shipment.route", "route, region = shipment.route"),
    ] {
        no_dispatch(&SHIPPING.replace(old, new));
    }
}
