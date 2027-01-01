//! The same terminal computation can be named once and called in two places.
use wanna_split::splits::planner::{analyze, render, Style};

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
