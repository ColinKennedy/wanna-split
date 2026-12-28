//! Only a complete set of substantial alternatives justifies a dispatch plan.
use read_that_back::splits::planner::{analyze, render, Style};

const PROFILE: &str = r#"def profile(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""
"#;

fn explicit_else() -> String {
    let (head, tail) = PROFILE.split_at(PROFILE.find("    address =").unwrap());
    let mut source = head.replace("if mode == \"contact\"", "elif mode == \"contact\"");
    source.push_str("    else:\n");
    for line in tail.lines() {
        source.push_str("    ");
        source.push_str(line);
        source.push('\n');
    }
    source
}

#[test]
fn an_explicit_chain_returns_three_helpers_as_one_plan() {
    let found = analyze(&explicit_else(), 3).unwrap();
    let plan = &found[0].plans[0];
    let ranges: Vec<_> = plan.iter().map(|op| (op.start, op.end)).collect();
    assert_eq!(ranges, [(5, 11), (13, 18), (20, 27)]);
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        let text = render(&found, style);
        assert_eq!(text.matches("Plan ").count(), 1, "{text}");
        assert_eq!(text.matches("return helper(...)").count(), 3, "{text}");
        assert!(
            text.contains("Keep selection and setup in the caller"),
            "{text}"
        );
        assert!(!text.contains("call for side effects"), "{text}");
    }
}

#[test]
fn independent_lookups_can_reuse_the_same_scratch_name() {
    for source in [PROFILE.to_owned(), explicit_else()] {
        let source = source
            .replace("phone = lookup", "alias = lookup")
            .replace("not phone", "not alias")
            .replace("= phone", "= alias")
            .replace("address = account", "alias = account")
            .replace("not address", "not alias")
            .replace("expired(address)", "expired(alias)")
            .replace("= address", "= alias");
        let found = analyze(&source, 1).unwrap();
        let plan = &found[0].plans[0];
        assert_eq!(plan.len(), 3);
        assert!(plan
            .iter()
            .all(|op| op.hidden == ["alias"] && op.inputs == ["account", "row"]));
    }
}

#[test]
fn reject_trailing_code_or_reads_outside_the_owning_branch() {
    let chain = explicit_else();
    no_dispatch(&format!("{chain}    log(row)\n"));
    no_dispatch(&chain.replace("area(account)", "area(account, alias)"));
    no_dispatch(&chain.replace("lookup(account)", "lookup(account, phone)"));
    no_dispatch(&chain.replace("{\"mode\": mode}", "{\"mode\": mode, \"old\": phone}"));
    no_dispatch(&chain.replace("elif mode", "elif phone"));
    no_dispatch(&chain.replace("return None, \"no number\"", "pass"));
}

#[test]
fn keep_setup_and_dispatch_visible_and_return_each_complete_alternative() {
    let found = analyze(PROFILE, 1).unwrap();
    let plan = &found[0].plans[0];
    assert_eq!(plan.len(), 3);
    for (op, (start, end, local)) in
        plan.iter()
            .zip([(5, 11, "alias"), (13, 18, "phone"), (19, 26, "address")])
    {
        assert_eq!((op.start, op.end), (start, end));
        assert_eq!(op.inputs, ["account", "row"]);
        assert_eq!(op.hidden, [local]);
        assert_eq!(op.fills.as_deref(), Some("row"));
        assert!(op.returns.is_none() && op.outputs.is_empty() && op.children.is_empty());
    }
}

#[test]
fn integer_modes_and_more_work_in_the_fallback_keep_the_same_interface() {
    let source = PROFILE
        .replace("\"public\"", "1")
        .replace("\"contact\"", "2")
        .replace("return row, \"\"", "return row, None")
        .replace(
            "    if expired(address):",
            "    if pending(address):\n        return None, 410\n    if expired(address):",
        );
    let found = analyze(&source, 1).unwrap();
    let plan = &found[0].plans[0];
    assert_eq!(plan.len(), 3);
    assert!(plan.iter().all(|op| op.fills.as_deref() == Some("row")));
    assert_eq!((plan[2].start, plan[2].end), (19, 28));
}

fn no_dispatch(source: &str) {
    assert_ne!(source, PROFILE);
    for finding in analyze(source, 10).unwrap() {
        for plan in finding.plans {
            assert!(
                plan.iter().all(|op| op.fills.is_none()),
                "{source}\n{plan:?}"
            );
        }
    }
}

#[test]
fn one_unrelated_or_incomplete_alternative_disqualifies_the_group() {
    for (old, new) in [
        ("mode == \"contact\"", "account == \"contact\""),
        ("mode == \"contact\"", "mode == \"public\""),
        ("if not phone:", "if not account:"),
        ("phone = lookup(account)", "phone = lookup(mode)"),
        ("row[\"phone\"] = phone", "row[\"phone\"] = lookup(account)"),
        ("row[\"area\"] = area(account)", ""),
        ("return None, \"no number\"", "return phone"),
        (
            "return row, \"\"\n    address",
            "return row, None\n    address",
        ),
        (
            "return row, \"\"\n    address",
            "return phone, \"\"\n    address",
        ),
    ] {
        no_dispatch(&PROFILE.replace(old, new));
    }
    no_dispatch(&PROFILE.replace("    return row, \"\"\n", "    return row\n"));
}

#[test]
fn keep_unsafe_bindings_effects_and_recursion_out_of_the_plan() {
    for (old, new) in [
        ("{\"mode\": mode}", "account.cache"),
        ("lookup(account)", "profile(account, mode)"),
        ("lookup(account)", "lookup(account, row)"),
        ("if not alias:", "if not (alias := clean(alias)):"),
        ("if not alias:", "if not alias or locals():"),
        ("row[\"phone\"]", "account[\"phone\"]"),
        ("row[\"area\"]", "row[account.key()]"),
        ("area(account)", "area(account, row)"),
        ("zone(account)", "zone(account, phone)"),
    ] {
        no_dispatch(&PROFILE.replace(old, new));
    }
}
