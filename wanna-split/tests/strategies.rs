//! Only a complete set of substantial alternatives justifies a dispatch plan.
use wanna_split::splits::planner::{analyze, render, Style};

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
