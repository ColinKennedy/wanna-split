//! A manager may suppress an exception even when its name gives no hint.
use read_that_back::splits::planner::analyze;

const PUBLISH: &str = "def publish(item, sink):
    if sink:
        with sink.guard():
            with log() as stream:
                stream.write(item)
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    announce()
    with sink:
        sink.write(label)
";

#[test]
fn unrelated_nested_and_later_contexts_do_not_block_an_operation() {
    let findings = analyze(PUBLISH, 3).unwrap();
    let [op] = findings[0].plans[0].as_slice() else {
        panic!("{findings:?}");
    };
    assert_eq!((op.start, op.end), (6, 8));
    assert_eq!(op.inputs, ["item"]);
    assert_eq!(op.outputs, ["label"]);
    assert_eq!(op.hidden, ["normalized", "raw"]);
}

#[test]
fn no_eager_argument_after_a_suppressed_write_or_deletion() {
    let source = "def render(source, order):
    with source:
        with trace() as stream:
            order = stream.read()
    with monitor():
        flush()
    items = collect(source)
    rows = [prepare(x, order) for x in items]
    text = join(rows)
    return show(text)
";
    for variant in [
        source.replace("source, order", "source"),
        source.replace("order = stream.read()", "del order"),
        source.replace("prepare(x, order)", "prepare(x, stream)"),
    ] {
        for finding in analyze(&variant, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert_ne!(op.outputs, ["text"], "{variant}\n{op:?}");
            }
        }
    }
    // If the context fails, the original parameter is still available.
    let findings = analyze(source, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (7, 9));
    assert_eq!(op.inputs, ["order", "source"]);
}

#[test]
fn keep_the_local_binding_of_an_earlier_context_read() {
    let source = PUBLISH
        .replace("stream.write(item)", "stream.write(name)")
        .replace(
            "raw = item.name",
            "name = item.name\n    raw = name.lower()",
        );
    for finding in analyze(&source, 3).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert_ne!(op.start, 6, "{op:?}");
        }
    }
}

#[test]
fn leave_async_contexts_alone() {
    let source = PUBLISH
        .replace("def publish", "async def publish")
        .replace("with sink:", "async with sink:");
    assert!(analyze(&source, 3).unwrap().is_empty());
}
