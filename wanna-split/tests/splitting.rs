//! Rule IDs identify the same operations in reports and ignore directives.

use wanna_split::codes::Code;

#[test]
fn stable_rule_ids() {
    let rules = [
        (Code::Clean, "WS201"),
        (Code::SharesVariables, "WS202"),
        (Code::Tangled, "WS203"),
        (Code::OnlyChecks, "WS204"),
        (Code::ReturnsAlways, "WS205"),
        (Code::ReturnsEarly, "WS206"),
        (Code::ReturnsEarlyWithSignal, "WS207"),
        (Code::Effect, "WS208"),
        (Code::Mutation, "WS209"),
        (Code::Reuse, "WS210"),
        (Code::YieldFrom, "WS211"),
        (Code::Closure, "WS212"),
        (Code::MultipleOutputs, "WS213"),
    ];
    assert_eq!(Code::ALL, rules.map(|(code, _)| code));
    assert!(Code::split_rules().eq(Code::ALL));
    for (code, id) in rules {
        assert_eq!(code.name(), id);
        assert_eq!(serde_json::to_value(code).unwrap(), id);
        assert!(Code::validate_selector(id).is_ok());
        assert!(code.explain().starts_with(id));
    }
}

#[test]
fn retired_ids_are_unavailable_to_selectors_and_ignores() {
    for selector in ["WS1", "WS10", "WS101", "WS102"] {
        assert!(Code::validate_selector(selector).is_err(), "{selector}");
    }
}
