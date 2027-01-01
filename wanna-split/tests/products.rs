//! Related products earn a shared boundary through their data dependencies.
use wanna_split::splits::planner::{analyze, render, Operation, Style};

fn plan(source: &str) -> Vec<Operation> {
    let findings = analyze(source, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("{source}\n{findings:?}")
    };
    finding.plans[0].clone()
}

fn reject(source: &str, unwanted: impl Fn(&Operation) -> bool) {
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(!unwanted(op), "{op:?}\n{source}");
        }
    }
}

const PARCELS: &str = "def parcels(stock, vip, guest, team):
    try:
        vip = {vip} if vip in stock else vip
        guest = {guest} if guest in stock else guest
        team = {team} if team in stock else team
        overlap = vip & guest & team
        if overlap:
            raise Conflict(overlap)
        combined = vip | guest | team
        if combined - stock:
            raise Missing(combined)
    except TypeError:
        raise Invalid()
    if not available(stock):
        raise Closed()
    for entry in stock:
        allocate(entry, vip, guest, team)
";

#[test]
fn replace_related_arguments_only_after_all_the_checks_succeed() {
    let op = &plan(PARCELS)[0];
    assert_eq!((op.start, op.end), (2, 15));
    assert_eq!(op.outputs, ["vip", "guest", "team"]);
    assert_eq!(op.hidden, ["combined", "overlap"]);
    assert!(op.mutates.is_empty());
    let review = render(&analyze(PARCELS, 1).unwrap(), Style::Review);
    assert!(review.contains("normalized values"));
    assert!(!review.contains("one traversal"));
    let pair = PARCELS
        .replace("        team = {team} if team in stock else team\n", "")
        .replace(", team", "")
        .replace(" & team", "")
        .replace(" | team", "");
    assert_eq!(plan(&pair)[0].outputs, ["vip", "guest"]);
    for changed in [
        PARCELS.replace("{guest}", "{vip}"),
        PARCELS.replace("guest in stock", "guest in team"),
        PARCELS.replace("vip & guest & team", "vip & guest"),
        PARCELS.replace("raise Invalid()", "pass"),
        PARCELS.replace("available(stock)", "available(stock.pop())"),
        PARCELS.replace("available(stock)", "available(vip)"),
    ] {
        reject(&changed, |op| op.outputs.len() == 3);
    }
}
