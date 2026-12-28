//! The callback stays at its original site, with its late-bound names.
use read_that_back::splits::planner::analyze;

const GROUPS: &str = "def show(records):
    groups = {}
    for record in records:
        timestamp = record.created
        year = timestamp.year
        groups[year] = record.name
    lines = []
    for year, name in sorted(groups.items(), key=lambda pair: pair[0]):
        lines.append(format_row(year, name))
    print(lines)
";

#[test]
fn a_sort_key_in_the_display_loop_leaves_the_producer_available() {
    let findings = analyze(GROUPS, 10).unwrap();
    let plans = &findings[0].plans;
    let op = &plans[0][0];
    assert_eq!((op.start, op.end), (2, 6));
    assert_eq!(op.inputs, ["records"]);
    assert_eq!(op.outputs, ["groups"]);
    assert!(plans.iter().flatten().all(|op| op.end < 8 || op.start > 8));
}

const LABEL: &str = "def show(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)
";

#[test]
fn unrelated_callbacks_and_their_parameters_do_not_own_caller_locals() {
    for callback in [
        "lambda clean: clean[0]",
        "lambda raw, *, clean: (raw, clean)",
        "lambda: lambda raw: raw",
        "lambda clean: lambda x=clean: x",
        "lambda label=label: label",
        "lambda target: target.apply(color), lambda out: out.apply(style)",
    ] {
        let source = LABEL.replace("render(label)", &format!("render(label, {callback})"));
        let found = analyze(&source, 3).unwrap();
        let op = &found[0].plans[0][0];
        assert_eq!((op.start, op.end), (2, 4), "{source}");
        assert_eq!(op.hidden, ["clean", "raw"]);
        assert_eq!(op.outputs, ["label"]);
    }
}

#[test]
fn a_shadowed_sort_before_the_producer_can_retain_its_key() {
    let source = LABEL.replace(
        "    raw =",
        "    sorted(rows, key=lambda clean: clean.name)\n    raw =",
    );
    let source = format!("sorted = register\n{source}");
    let findings = analyze(&source, 10).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (4, 6));
    assert_eq!(op.hidden, ["clean", "raw"]);
}

#[test]
fn a_default_can_still_observe_the_callers_locals() {
    let source = LABEL.replace("render(label)", "render(label, lambda ns=locals(): ns)");
    assert!(analyze(&source, 10).unwrap().is_empty());
}

#[test]
fn a_late_read_can_precede_or_follow_the_binding() {
    for callback in [
        "lambda: clean",
        "lambda target: target.apply(clean)",
        "lambda: lambda: clean",
        "lambda: lambda clean=clean: clean",
        "lambda x: [clean for y in x]",
        "lambda x: x, lambda: clean",
    ] {
        let observe = format!("observe({callback})\n    ");
        for before in ["raw =", "return render"] {
            let source = LABEL.replace(before, &format!("{observe}{before}"));
            assert!(analyze(&source, 10).unwrap().is_empty(), "{source}");
        }
    }
}

#[test]
fn unverified_callbacks_stay_in_the_caller_even_without_a_capture() {
    for call in [
        "choose(raw, key=lambda x: x.name)",
        "sorted(raw, key=lambda x: x[0])",
        "sorted(raw, key=lambda x=raw: x.name)",
        "sorted(raw, key=lambda x: x.name())",
    ] {
        let source = LABEL.replace("raw.strip()", call);
        assert!(analyze(&source, 10).unwrap().is_empty(), "{source}");
    }
    let eager = LABEL.replace("raw.strip()", "sorted(raw, key=lambda x: x.name)");
    assert!(!analyze(&eager, 1).unwrap().is_empty());
    let shadowed = format!("sorted = hold\n{eager}");
    assert!(analyze(&shadowed, 10).unwrap().is_empty());
}
