//! The same terminal computation can be named once and called in two places.
use read_that_back::splits::planner::{analyze, render, Style};

const RESTORE: &str = "def restore(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result
";

#[test]
fn repeated_updates_take_different_owners_and_finish_each_before_the_next() {
    let found = analyze(RESTORE, 1).unwrap();
    let [a, b] = found[0].plans[0].as_slice() else {
        panic!("{found:?}")
    };
    assert_eq!((a.start, a.end, b.start, b.end), (3, 5, 6, 8));
    for (op, receiver) in [(a, "source"), (b, "result")] {
        assert_eq!(op.reuse, Some(3));
        assert_eq!(
            op.inputs,
            [receiver, "adjustment", "fallback", "field", "high"]
        );
        assert_eq!(op.mutates, [receiver]);
        assert!(op.outputs.is_empty() && op.returns.is_none());
    }
    let report = render(&found, Style::Review);
    assert!(report.contains("one shared private helper"));
    assert!(report.contains("nested helper can capture adjustment, fallback, field, high"));
    assert!(!report.contains("return shared_helper"));
}

#[test]
fn include_every_matching_site_without_moving_intervening_work() {
    let before = "    for _, _, r in source.records(active=True):
        r[field] = high - (r.get(field, fallback) - adjustment)
    notify.changed(source)
";
    let source = RESTORE.replace("    result =", &format!("{before}    result ="));
    let found = analyze(&source, 1).unwrap();
    let ops = &found[0].plans[0];
    let calls: Vec<_> = ops.iter().map(|op| (op.start, op.end, op.reuse)).collect();
    assert_eq!(calls, [(2, 4, Some(2)), (6, 8, Some(2)), (9, 11, Some(2))]);
    for changed in [
        source.replacen(" - adjustment", " + adjustment", 1),
        source.replacen("_, _, r in", "r in", 1),
    ] {
        let found = analyze(&changed, 1).unwrap();
        let ops = &found[0].plans[0];
        assert_eq!(ops.len(), 2);
        assert!(ops.iter().all(|op| op.reuse == Some(6)));
    }
}

#[test]
fn direct_indexed_updates_also_share_a_helper() {
    let source = "def apply(first, second, factor):
    for item in first.values():
        item['cost'] = item['cost'] * factor
    flush(first)
    for item in second.values():
        item['cost'] = item['cost'] * factor
    flush(second)
";
    let found = analyze(source, 1).unwrap();
    let [a, b] = found[0].plans[0].as_slice() else {
        panic!("{found:?}")
    };
    assert_eq!(a.reuse, Some(2));
    assert_eq!(b.reuse, a.reuse);
    assert_eq!(a.inputs, ["first", "factor"]);
    assert_eq!(b.inputs, ["second", "factor"]);
}

#[test]
fn a_shared_write_includes_the_receiver_and_the_exact_following_action() {
    no_shared_helper(&RESTORE.replace("notify.changed", "notify.pop"));
    for (old, new) in [
        ("notify.changed(result)", "notify.changed(source)"),
        ("notify.changed(result)", "notify.saved(result)"),
        ("notify.changed(result)", "notify.changed(result, field)"),
        (
            "result.records(active=True)",
            "result.records(active=False)",
        ),
        ("row.get(field, fallback)", "row.get(field, 0)"),
        ("row[field]", "row['other']"),
        ("return result", "return row"),
        (
            "notify.changed(source)",
            "notify.changed(source)\n    trace(entry)",
        ),
        (
            "result = transform(source)",
            "if fallback:\n        result = transform(source)",
        ),
    ] {
        no_shared_helper(&RESTORE.replace(old, new));
    }
    no_shared_helper(&RESTORE.replace(" - adjustment", " - adjustment.pop()"));
    no_shared_helper(&RESTORE.replace("result", "source"));
}

const LABELS: &str = r#"def labels(raw, selected):
    def default():
        return tuple()
    groups = parse(raw)
    if not groups:
        values = []
        for item in raw.split(","):
            item = item.strip()
            if item and item not in values:
                values.append(item)
        return tuple(values)
    for key, values in groups:
        if key != selected:
            continue
        labels_out = []
        for word in values.split(","):
            word = word.strip()
            if word and word not in labels_out:
                labels_out.append(word)
        return tuple(labels_out)
    return default()
"#;

#[test]
fn one_helper_at_both_exits_with_different_names_and_a_reused_binding() {
    let found = analyze(LABELS, 1).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}")
    };
    let [first, second] = finding.plans[0].as_slice() else {
        panic!("{finding:?}")
    };
    assert_eq!((first.start, first.end), (6, 11));
    assert_eq!((second.start, second.end), (15, 20));
    assert_eq!(first.inputs, ["raw"]);
    assert_eq!(second.inputs, ["values"]);
    assert_eq!(first.hidden, ["item"]);
    assert_eq!(second.hidden, ["labels_out", "word"]);
    assert_eq!(first.returns.as_deref(), Some("tuple(values)"));
    assert_eq!(second.returns.as_deref(), Some("tuple(labels_out)"));
    for op in [first, second] {
        assert_eq!(op.reuse, Some(6));
        assert!(op.outputs.is_empty() && op.children.is_empty());
    }
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        let text = render(&found, style);
        assert_eq!(
            text.matches("one shared private helper").count(),
            1,
            "{text}"
        );
        assert!(text.contains("return shared_helper(raw)"), "{text}");
        assert!(text.contains("return shared_helper(values)"), "{text}");
        assert!(!text.contains("call for side effects"), "{text}");
    }
}

fn no_shared_helper(source: &str) {
    assert_ne!(source, LABELS);
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.reuse.is_none(), "{source}");
        }
    }
}

#[test]
fn direct_list_returns_and_shared_item_names_still_match() {
    let source = LABELS
        .replace("word", "item")
        .replace("tuple(values)", "values")
        .replace("tuple(labels_out)", "labels_out");
    let found = analyze(&source, 1).unwrap();
    let [first, second] = found[0].plans[0].as_slice() else {
        panic!("{found:?}")
    };
    assert_eq!(first.reuse, Some(6));
    assert_eq!(second.reuse, first.reuse);
    assert_eq!(first.hidden, ["item"]);
    assert_eq!(second.hidden, ["item", "labels_out"]);
}

#[test]
fn the_pair_must_preserve_globals_scope_and_the_entire_computation() {
    let source = LABELS
        .replace("item.strip()", "clean(item)")
        .replace("word.strip()", "clean(word)");
    let found = analyze(&source, 1).unwrap();
    assert_eq!(found[0].plans[0][0].reuse, Some(6));
    no_shared_helper(&source.replace("clean(word)", "normalize(word)"));
    no_shared_helper(&source.replace("clean(", "labels("));
    no_shared_helper(&format!("tuple = convert\n{source}"));
    no_shared_helper(
        &source
            .replace("            item = clean(item)\n", "")
            .replace("            word = clean(word)\n", ""),
    );
    no_shared_helper(
        &source
            .replace("clean(item)", "clean(item, item)")
            .replace("clean(word)", "clean(word, values)"),
    );
}

#[test]
fn local_renaming_cannot_hide_different_operations_or_aliasing() {
    for (before, after) in [
        ("values.split(\",\")", "values.split(\";\")"),
        ("word.strip()", "word.lstrip()"),
        ("tuple(labels_out)", "list(labels_out)"),
        ("word not in", "word in"),
        ("word and word", "word or word"),
        (
            "word and word not in labels_out",
            "word not in labels_out and word",
        ),
        ("word and word", "word and values"),
        ("labels_out.append(word)", "labels_out.append(values)"),
        ("word = word.strip()", "word = normalize(word)"),
        ("labels_out = []", "labels_out = values"),
    ] {
        no_shared_helper(&LABELS.replace(before, after));
    }
}

#[test]
fn both_sides_need_safe_independent_work() {
    for (before, after) in [
        ("return tuple()", "return tuple(item)"),
        ("return tuple()", "return tuple(values)"),
        ("return default()", "return item"),
        ("word.strip()", "labels(word, selected)"),
        ("labels_out = []", "trace(); labels_out = []"),
        (
            "return tuple(labels_out)",
            "return tuple(labels_out)\n        trace()",
        ),
        (
            "return tuple(labels_out)",
            "return tuple(labels_out) if word else None",
        ),
    ] {
        no_shared_helper(&LABELS.replace(before, after));
    }
}

#[test]
fn identical_text_with_an_extra_scope_or_dynamic_binding_is_not_reusable() {
    let shared = LABELS.replace("word", "item");
    for value in [
        "clean(item, locals())",
        "clean(item, [x for x in item])",
        "clean(item, (item := item.strip()))",
        "f'{item=}'",
    ] {
        no_shared_helper(&shared.replace("item.strip()", value));
    }
}

const EXPAND: &str = "def compose(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)
";

#[test]
fn read_each_source_after_its_own_initializer_and_store_the_converted_result() {
    let found = analyze(EXPAND, 1).unwrap();
    let [a, b] = found[0].plans[0].as_slice() else {
        panic!("{found:?}")
    };
    assert_eq!((a.start, a.end, b.start, b.end), (3, 10, 12, 19));
    for (op, target, source) in [
        (a, "headers", "fields.head"),
        (b, "trailers", "fields.tail"),
    ] {
        assert_eq!(op.reuse, Some(3));
        assert_eq!(op.inputs, [target, source]);
        assert_eq!(op.mutates, [target]);
        assert_eq!(op.outputs, [target]);
    }
    for style in [Style::Ranges, Style::Review] {
        let report = render(&found, style);
        assert!(
            report.contains("headers = shared_helper(headers, fields.head)"),
            "{report}"
        );
        assert!(
            report.contains("trailers = shared_helper(trailers, fields.tail)"),
            "{report}"
        );
        assert!(!report.contains("return shared_helper") && !report.contains("can capture"));
    }
}

#[test]
fn shared_expansions_require_the_same_steps_effects_and_independent_locals() {
    for (old, new) in [
        ("clean(row)", "normalize(row)"),
        ("if word]", "if not word]"),
        ("entry.split(',')", "entry.split(':')"),
        ("'missing'", "'incomplete'"),
        ("if not values:", "if not key:"),
        ("headers[key].update", "headers[key].extend"),
        ("list(headers.items())", "tuple(headers.items())"),
        ("fields.head", "fetch(fields.head)"),
        ("fields.head", "fields.head or []"),
        ("clean(row)", "clean(row, fields.head)"),
        ("words[0]", "words.pop()"),
        (
            "headers[key].update(values)",
            "audit(values)\n        headers[key].update(values)",
        ),
        (
            "return send(headers, trailers)",
            "return send(headers, trailers, key)",
        ),
        ("trailers = buckets()", "trailers = headers"),
        ("trailers = buckets()", "trailers = buckets(1)"),
        (
            "trailers = buckets()",
            "audit(key)\n    trailers = buckets()",
        ),
    ] {
        no_shared_helper(&EXPAND.replacen(old, new, 1));
    }
    for unsafe_read in [
        "clean(row, fields.head)",
        "clean(row.pop())",
        "clean((last := row))",
    ] {
        no_shared_helper(&EXPAND.replace("clean(row)", unsafe_read));
    }
    no_shared_helper(&EXPAND.replace(".update(values)", ".pop(values)"));
    no_shared_helper(&EXPAND.replace(".update(values)", ".update(values.pop())"));
    no_shared_helper(&EXPAND.replace(
        "values = words[1:]",
        "values = words[1:]\n        audit(values)",
    ));
    no_shared_helper(&EXPAND.replace(
        "return send(headers, trailers)",
        "return send(headers, trailers, lambda: entry)",
    ));
}
