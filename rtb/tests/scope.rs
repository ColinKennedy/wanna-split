use read_that_back::splits::planner::analyze;

const PREPARE: &str = "def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)
";

#[test]
fn keep_cache_reads_and_writes_in_the_caller() {
    let source = PREPARE
        .replace(
            "    raw =",
            "    global cached\n    if cached:\n        return cached\n    raw =",
        )
        .replace("    return render", "    cached = label\n    return render");
    let found = analyze(&source, 3).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (5, 7));
    assert_eq!(op.inputs, ["item"]);
    assert_eq!(op.outputs, ["label"]);
    for lookup in ["cached.name", "item.name or cached", "cached(item)"] {
        let variant = source.replace("item.name", lookup);
        assert!(analyze(&variant, 3).unwrap().is_empty(), "{variant}");
    }
    let shared = PREPARE.replace("    raw =", "    global normalized\n    raw =");
    assert!(analyze(&shared, 3).unwrap().is_empty());
}

#[test]
fn leave_the_context_manager_and_its_contents_in_place() {
    let after = PREPARE.replace(
        "    return render",
        "    with report():\n        return render",
    );
    let found = analyze(&after, 3).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 4));
    let inside = PREPARE.replace("\n    ", "\n        ").replacen(
        "    raw =",
        "with report():\n        raw =",
        1,
    );
    assert!(analyze(&inside, 3).unwrap().is_empty());
}

const SECTIONS: &str = "def publish(path, catalog, order):
    with open(path) as stream:
        raw = stream.read()
    records = parse(raw)
    header = title(records)
    choices = select(records, catalog)
    if not choices:
        section = ''
    else:
        rows = render(choices, order=order)
        section = ' '.join(rows)
    return header + section
";

#[test]
fn a_completed_context_does_not_hide_a_later_independent_calculation() {
    let findings = analyze(SECTIONS, 3).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("{findings:?}")
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}")
    };
    assert_eq!((op.start, op.end), (6, 11));
    assert_eq!(op.inputs, ["catalog", "order", "records"]);
    assert_eq!(op.hidden, ["choices", "rows"]);
    assert_eq!(op.outputs, ["section"]);
}

#[test]
fn suppressed_failure_cannot_turn_a_delayed_read_into_an_early_argument() {
    for source in [
        SECTIONS.replace("order=order", "order=raw"),
        SECTIONS.replace("order=order", "order=stream"),
        SECTIONS.replace(
            "raw = stream.read()",
            "raw = stream.read()\n        del order",
        ),
        SECTIONS.replace("    records = parse(raw)", "        records = parse(raw)"),
    ] {
        for finding in analyze(&source, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert_ne!(op.outputs, ["section"], "{op:?}\n{source}");
            }
        }
    }
}

#[test]
fn an_iteration_variable_inside_a_nested_function_is_private_to_its_generator() {
    let source = PREPARE.replace(
        "    return render(label)",
        "    def labels(entries):\n        return set(item.name for item in entries)\n    return render(label, labels)",
    );
    let found = analyze(&source, 3).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 4));
    assert_eq!(op.inputs, ["item"]);
    for replacement in [
        "item.name for item in raw",
        "item.name + normalized for item in entries",
        "item.name for item in entries if normalized",
        "item.name for item in entries) or (normalized",
    ] {
        let nested = source.replace("item.name for item in entries", replacement);
        assert!(analyze(&nested, 3).unwrap().is_empty(), "{nested}");
    }
}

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

const SEPARATE: &str = "def describe(record, fields):
    before = sorted(field.name for field in fields)
    raw = record.name
    normalized = raw.strip()
    label = normalized.upper()
    after = sorted(field.unit for field in fields)
    return render(before, label, after)
";

#[test]
fn eager_collections_constrain_only_the_range_that_moves_them() {
    for source in [
        SEPARATE.to_owned(),
        SEPARATE.replace("sorted(", "tuple("),
        SEPARATE.replace("field.unit", "label.format(field.unit)"),
    ] {
        let found = analyze(&source, 3).unwrap();
        let op = &found[0].plans[0][0];
        assert_eq!((op.start, op.end), (3, 5));
        assert_eq!(op.inputs, ["record"]);
        assert_eq!(op.outputs, ["label"]);
        assert_eq!(op.hidden, ["normalized", "raw"]);
    }
    for source in [
        format!("sorted = keep\n{SEPARATE}"),
        SEPARATE.replace("record, fields", "record, fields, sorted"),
        SEPARATE.replace("field.name", "(last := field.name)"),
        SEPARATE.replace("field.unit", "raw.format(field.unit)"),
        SEPARATE.replace("sorted(", "("),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

const PREDICATE: &str = "def select(item, rules):
    if any(policy.matches(item, rule) for rule in rules):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)
";

#[test]
fn each_eager_consumer_still_protects_its_own_captures() {
    let source = "def describe(record, fields):
    raw = record.name
    normalized = raw.strip()
    labels = sorted(normalized.format(field) for field in fields)
    units = sorted(field.unit for field in fields)
    return render(labels, units)
";
    for caller in [
        source.to_owned(),
        source.replace("sorted(normalized.format", "any(normalized.format"),
    ] {
        assert!(analyze(&caller, 3).unwrap().is_empty(), "{caller}");
    }
    let direct = source.replace(
        "sorted(normalized.format(field) for field in fields)",
        "normalized.upper()",
    );
    assert!(!analyze(&direct, 1).unwrap().is_empty());
}

#[test]
fn keep_a_short_circuit_predicate_in_the_caller_and_plan_the_next_operation() {
    for source in [PREDICATE.to_owned(), PREDICATE.replace("any(", "all(")] {
        let found = analyze(&source, 3).unwrap();
        let op = &found[0].plans[0][0];
        assert_eq!((op.start, op.end), (4, 6));
        assert_eq!(op.inputs, ["item"]);
        assert_eq!(op.outputs, ["label"]);
    }
    for source in [
        format!("from tools import later as any\n{PREDICATE}"),
        PREDICATE.replace("item, rules", "item, rules, any"),
        PREDICATE.replace("any(", "later("),
        PREDICATE.replace("item, rule)", "(last := item), rule)"),
        PREDICATE.replace("item, rule)", "item.pop(), rule)"),
        PREDICATE.replace("item, rule)", "(x for x in item), rule)"),
        PREDICATE.replace("for rule in rules", "for rule in rules if rule"),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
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
fn an_eager_collection_can_read_a_fallback_iterable_in_place() {
    for constructor in ["set", "list"] {
        let source = PREPARE.replace(
            "    return render(label)",
            &format!(
                "    seen = {constructor}(entry.name for entry in item.entries or [])\n    return render(label, seen)"
            ),
        );
        let found = analyze(&source, 1).unwrap();
        let op = &found[0].plans[0][0];
        assert_eq!((op.start, op.end), (2, 4));
        assert_eq!(op.inputs, ["item"]);
        assert_eq!(op.outputs, ["label"]);
        assert_eq!(op.hidden, ["normalized", "raw"]);
        for blocked in [
            format!("from helpers import store as {constructor}\n{source}"),
            source.replace("prepare(item)", &format!("prepare(item, {constructor})")),
            source.replace("entry.name", "(raw := entry.name)"),
            source.replace("entry.name", "entry.name + raw"),
            source.replace("item.entries or []", "(item for _ in records)"),
        ] {
            assert!(analyze(&blocked, 3).unwrap().is_empty(), "{blocked}");
        }
    }
}

#[test]
fn collecting_items_cannot_hide_a_destructive_read() {
    for expression in [
        "list(row.pop() for row in rows)",
        "set(row.name for row in rows if row.pop())",
        "set(row.name for row in rows.pop() or [])",
    ] {
        let source = format!(
            "def render(rows):
    entries = {expression}
    normalized = clean(entries)
    label = normalized.name
    return display(label)
"
        );
        for finding in analyze(&source, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(op.start > 2, "{expression}\n{op:?}");
            }
        }
        let source = PREPARE.replace(
            "def prepare(item):",
            &format!("def prepare(item, rows):\n    consume({expression})"),
        );
        let result = analyze(&source, 1).unwrap();
        let op = &result[0].plans[0][0];
        assert_eq!((op.start, op.end), (3, 5));
    }
}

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

const CHOICE: &str = "def select(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)
";

#[test]
fn a_first_match_can_keep_the_search_key_and_iterables_private() {
    for option in [", strict=True", ", strict=False", ""] {
        let source = CHOICE.replace(", strict=True", option);
        let findings = analyze(&source, 1).unwrap();
        let op = &findings[0].plans[0][0];
        assert_eq!((op.start, op.end), (2, 5));
        assert_eq!(op.inputs, ["menu", "title"]);
        assert_eq!(op.hidden, ["candidates", "labels", "wanted"]);
        assert_eq!(op.outputs, ["selected"]);
    }
}

#[test]
fn a_first_match_can_read_an_explicit_parameter_in_its_filter() {
    let source = "def choose(menu, minimum):
    section = menu.active
    items = section.items
    selected = next(item for item in items if item.visible if item.score > minimum)
    return show(selected)
";
    for variant in [
        source.to_owned(),
        source
            .replace("next(item", "next((item")
            .replace("minimum)\n", "minimum), 0)\n"),
    ] {
        let findings = analyze(&variant, 1).unwrap();
        let op = &findings[0].plans[0][0];
        assert_eq!(op.inputs, ["menu", "minimum"]);
        assert_eq!(op.outputs, ["selected"]);
    }
}

#[test]
fn first_match_requires_known_consumption_and_local_reads() {
    for (from, to) in [
        ("next(", "search.next("),
        ("zip(", "pair.zip("),
        ("strict=True", "strict=flag"),
        ("strict=True", "reverse=True"),
        ("candidates, labels", "candidates, fetch(labels)"),
        ("candidates, labels", "candidates, *labels"),
        (", None)", ", fallback())"),
        ("c for c", "(saved := c) for c"),
        ("c for c", "(x for x in c) for c"),
        ("c for c", "(c for () in candidates) for c"),
        ("c for c", "c async for c"),
        ("c for c", "c for c in candidates for c"),
        ("== wanted", "== wanted and external"),
        ("== wanted", "== wanted and locals()"),
    ] {
        let source = CHOICE.replace(from, to);
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn next_and_zip_must_both_resolve_to_builtins() {
    let nested = CHOICE
        .lines()
        .map(|line| format!("    {line}\n"))
        .collect::<String>();
    for name in ["next", "zip"] {
        for source in [
            format!("def factory({name}):\n{nested}    return select\n"),
            format!("{name} = custom\n{CHOICE}"),
            format!("{CHOICE}\nfrom custom import {name}"),
            CHOICE.replace("menu, title", &format!("menu, title, {name}")),
            CHOICE.replace(
                "    candidates =",
                &format!("    {name} = custom\n    candidates ="),
            ),
        ] {
            assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
        }
    }
    let wildcard = format!("from helpers import *\n{CHOICE}");
    assert!(analyze(&wildcard, 3).unwrap().is_empty());
}
