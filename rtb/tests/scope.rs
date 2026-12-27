use read_that_back::splits::planner::analyze;

#[test]
fn a_later_closure_does_not_hide_an_independent_validation_step() {
    let source = "def normalize(entries, aliases):
    for name, value in list(entries.items()):
        problem = None
        if not name.isidentifier():
            problem = 'Invalid name'
        else:
            try:
                reference = parse(value)
            except ValueError as exc:
                problem = str(exc)
            else:
                if not reference.source:
                    problem = 'Missing source'
        if problem:
            report(name, problem)
            del entries[name]

    def resolve(key):
        return aliases[key]

    return resolve
";
    let findings = analyze(source, 3).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (3, 13));
    assert_eq!(op.inputs, ["name", "value"]);
    assert_eq!(op.outputs, ["problem"]);
    assert!(findings[0].plans.iter().flatten().all(|op| op.end < 18));
}

#[test]
fn definitions_and_the_names_they_observe_stay_in_the_caller() {
    for observer in [
        "return normalized",
        "return locals()",
        "nonlocal normalized\n        normalized = None",
        "def indirect():\n            return normalized\n        return indirect",
    ] {
        let source = format!(
            "def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def describe():
        {observer}
    return render(label, describe)
"
        );
        assert!(analyze(&source, 3).unwrap().is_empty(), "{observer}");
    }
}

const ROW: &str = "def summarize(row, names):
    top = min(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)
";

#[test]
fn immediately_consumed_iteration_variables_do_not_cross_the_interface() {
    let findings = analyze(ROW, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 5));
    assert_eq!(op.inputs, ["names", "row"]);
    assert_eq!(op.outputs, ["summary"]);
    assert_eq!(op.hidden, ["bottom", "labels", "top"]);
}

#[test]
fn reject_delayed_reads_writes_and_uncertain_consumers() {
    for replacement in [
        "min(r[1] + offset for _, r in row)",
        "min(r[1] for _, r in row if keep)",
        "min((last := r[1]) for _, r in row)",
        "min(x for _, r in row for x in r)",
        "min(r[1] async for _, r in row)",
        "collect(r[1] for _, r in row)",
        "separator.join(x for x in row)",
        "(r[1] for _, r in row)",
    ] {
        let source = ROW.replace("min(r[1] for _, r in row)", replacement);
        assert!(analyze(&source, 3).unwrap().is_empty(), "{replacement}");
    }
    for source in [
        ROW.replace("row, names", "row, names, min"),
        ROW.replace("    top =", "    max = collect\n    top ="),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn module_bindings_can_replace_the_generator_consumer() {
    for binding in [
        "from helpers import stream as min",
        "import helpers as max",
        "from helpers import *",
        "min = stream",
        "def max(items): return items",
    ] {
        let source = format!("{ROW}\n{binding}\n");
        assert!(analyze(&source, 3).unwrap().is_empty(), "{binding}");
    }
    // The spelling in another scope does not shadow this module's builtin.
    let source = format!(
        "vals = [min for min in xs]\ndef other(min): return min\nclass A:\n    max = stream\n{ROW}"
    );
    assert_eq!(analyze(&source, 1).unwrap().len(), 1);
}

const RENDER: &str = "def factory(prefix):
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = prefix + str(widest)
        return emit(title)
    return render
";

#[test]
fn a_nested_target_cannot_silently_drop_a_closure_input() {
    for source in [
        RENDER.to_owned(),
        RENDER.replace("prefix + str(widest)", "render(widest)"),
        RENDER.replace(
            "factory(prefix):",
            "factory():\n    import helpers as prefix",
        ),
        RENDER.replace("factory(prefix):", "factory():").replace(
            "    return render",
            "    prefix = label()\n    return render",
        ),
        RENDER
            .replace("factory(prefix):", "factory(max):")
            .replace("prefix + ", ""),
    ] {
        assert!(analyze(&source, 10).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn independent_steps_in_a_closure_can_still_move() {
    let source = RENDER
        .replace("prefix + ", "")
        .replace("emit(title)", "emit(prefix, title)");
    let findings = analyze(&source, 1).unwrap();
    assert_eq!(findings[0].function, "factory.render");
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (3, 5));
    assert_eq!(op.inputs, ["rows"]);

    let shadowed = RENDER.replace("render(rows)", "render(rows, prefix)");
    let findings = analyze(&shadowed, 1).unwrap();
    assert_eq!(findings[0].plans[0][0].inputs, ["prefix", "rows"]);
}
