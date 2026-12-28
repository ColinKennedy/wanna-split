//! A repeated write sequence belongs with the branch preparing its value.
use read_that_back::splits::planner::analyze;

const STREAM: &str = r#"def emit(out, items, cursor):
    for i, symbol in enumerate(items):
        if needs_escape(symbol):
            if symbol in known:
                payload = replace(symbol)
            elif symbol > 0:
                payload = long_form(symbol)
            else:
                payload = short_form(symbol)
            out.total += size(payload)
            if out.codec:
                payload = pack(out.codec, payload)
            out.write(payload)
            cursor = i + 1
        if should_wrap(cursor, i):
            payload = items[cursor:i]
            if cursor < i:
                cursor = i
            out.total += size(payload)
            if out.codec:
                payload = pack(out.codec, payload)
            out.write(payload)
            out.indent()
            out.fresh = True
            if items[cursor] == " ":
                payload = "!"
                out.total += size(payload)
                if out.codec:
                    payload = pack(out.codec, payload)
                out.write(payload)
    return cursor
"#;

#[test]
fn emit_the_selected_value_and_the_continuation_with_distinct_interfaces() {
    let plans = analyze(STREAM, 1).unwrap();
    let [selected, continuation] = plans[0].plans[0].as_slice() else {
        panic!("{plans:?}")
    };
    assert_eq!((selected.start, selected.end), (4, 13));
    assert_eq!(selected.inputs, ["out", "symbol"]);
    assert!(selected.outputs.is_empty());
    assert_eq!(selected.mutates, ["out"]);
    assert_eq!((continuation.start, continuation.end), (16, 30));
    assert_eq!(continuation.inputs, ["cursor", "i", "items", "out"]);
    assert_eq!(continuation.mutates, ["out"]);
    assert_eq!(continuation.outputs, ["cursor"]);
    // A scratch spelling used by both branches has not disappeared in either alone.
    assert!(selected.hidden.is_empty() && continuation.hidden.is_empty());
}

#[test]
fn an_emission_cannot_also_consume_an_input() {
    for (from, to, start) in [
        ("replace(symbol)", "replace(symbol.pop())", 4),
        ("items[cursor:i]", "items.pop(cursor)", 16),
    ] {
        let source = STREAM.replace(from, to);
        let findings = analyze(&source, 3).unwrap();
        assert!(
            findings
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .all(|op| op.start != start),
            "{source}"
        );
    }
}

#[test]
fn exclude_unrelated_effects_foreign_receivers_and_repeated_partial_writes() {
    for source in [
        STREAM.replace("out.indent()", "audit(items)"),
        STREAM.replace("out.fresh = True", "out.fresh = other()"),
        STREAM.replace(
            "out.write(payload)\n    return",
            "other.write(payload)\n    return",
        ),
        STREAM.replace("cursor = i\n", "cursor = increment(i)\n"),
        STREAM.replace("payload = \"!\"", "payload = side_effect()"),
        STREAM.replace("items[cursor:i]", "items[:i]"),
    ] {
        let ops = analyze(&source, 3).unwrap();
        assert!(
            !ops.iter()
                .flat_map(|f| f.plans.iter().flatten())
                .any(|op| op.start == 16 && op.end == 30),
            "{source}"
        );
    }
    let single = STREAM
        .split("        if should_wrap")
        .next()
        .unwrap()
        .to_owned()
        + "    return cursor\n";
    assert!(!analyze(&single, 3)
        .unwrap()
        .iter()
        .flat_map(|f| f.plans.iter().flatten())
        .any(|op| op.start == 4 && op.end == 13));
}
