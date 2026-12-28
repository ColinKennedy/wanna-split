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
fn later_loops_can_reuse_the_name_of_an_earlier_context_target() {
    let source = "def publish(rows, catalog):
    with updating():
        for key in rows:
            unregister(key)
    pending = []
    for value in catalog.initial:
        if value.id in rows:
            pending.append(value)
    for key in rows:
        try:
            value = catalog[key]
        except KeyError:
            pass
        else:
            pending.append(value)
    save(pending)
";
    let found = analyze(source, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (5, 15));
    assert_eq!(op.inputs, ["catalog", "rows"]);
    assert_eq!(op.outputs, ["pending"]);
    assert_eq!(op.hidden, ["value"]);
}

#[test]
fn leave_async_contexts_alone() {
    let source = PUBLISH
        .replace("def publish", "async def publish")
        .replace("with sink:", "async with sink:");
    assert!(analyze(&source, 3).unwrap().is_empty());
}

const WRITE: &str = "def publish(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(path) as output:
            output.write(template)
    notify(paths)
";

const COLLECT: &str = "def filter_rows(values, records):
    ignored = set()
    for item in values:
        if is_source(item):
            try:
                with open_source(item) as source:
                    ignored.update(source.read().splitlines())
            except OSError:
                pass
        else:
            ignored.add(item)
    return select(records, ignored)
";

#[test]
fn one_prepared_value_supplies_a_loop_of_private_writers() {
    let findings = analyze(WRITE, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (3, 6));
    assert_eq!(op.inputs, ["paths", "title"]);
    assert_eq!(op.hidden, ["output", "path", "template"]);
    assert!(op.outputs.is_empty() && op.mutates.is_empty());
}

const SEND: &str = "def dispatch(root, batches):
    for batch in batches:
        target = locate(root, batch)
        if batch.channels:
            endpoints = [resolve(target, key) for key in batch.channels]
            if not ready(endpoints[-1]):
                activate(endpoints[-1])
            payload = build_packet()
            for endpoint in endpoints:
                with connection(endpoint) as stream:
                    stream.send(payload)
            target = endpoints[-1]
        confirm(target)
";

#[test]
fn a_checked_endpoint_replaces_the_input_only_after_every_send() {
    for source in [
        SEND.to_owned(),
        SEND.replace("[-1]", "[0]").replace("not ready", "idle"),
    ] {
        let findings = analyze(&source, 1).unwrap();
        let [op] = findings[0].plans[0].as_slice() else {
            panic!("{findings:?}");
        };
        assert_eq!((op.start, op.end), (5, 12));
        assert_eq!(op.inputs, ["batch", "target"]);
        assert_eq!(op.outputs, ["target"]);
        assert_eq!(op.hidden, ["endpoint", "endpoints", "payload", "stream"]);
        assert!(op.mutates.is_empty());
    }
}

#[test]
fn keep_unrelated_setup_and_escaping_bindings_outside_the_writer() {
    for source in [
        SEND.replace("resolve(target, key)", "resolve(root, key)"),
        SEND.replace("ready(endpoints[-1])", "ready(endpoints[0])"),
        SEND.replace("activate(endpoints[-1])", "activate(batch)"),
        SEND.replace("[-1]", "[batch.index]"),
        SEND.replace("in endpoints:", "in batch.channels:"),
        SEND.replace("target = endpoints[-1]", "target = endpoints[0]"),
        SEND.replace("target = endpoints[-1]", "target = batch.channels[-1]"),
        SEND.replace("build_packet()", "endpoints.pop()"),
        SEND.replace("confirm(target)", "confirm(target, endpoints)"),
        SEND.replace("confirm(target)", "confirm(target, stream)"),
        SEND.replace(
            "stream.send(payload)",
            "stream.send(payload)\n                    record(endpoint)",
        ),
        SEND.replace(
            "target = locate(root, batch)",
            "with guard():\n            target = locate(root, batch)",
        ),
    ] {
        for finding in analyze(&source, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(!(op.start <= 6 && op.end >= 11), "{op:?}\n{source}");
            }
        }
    }
}

#[test]
fn direct_and_resource_backed_items_feed_one_private_collection() {
    let findings = analyze(COLLECT, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 11));
    assert_eq!(op.inputs, ["values"]);
    assert_eq!(op.hidden, ["item", "source"]);
    assert_eq!(op.outputs, ["ignored"]);
}

#[test]
fn no_partial_or_escaping_resource_loops() {
    for source in [
        WRITE.replace("notify(paths)", "notify(output)"),
        WRITE.replace("output.write(template)", "other.write(template)"),
        WRITE.replace("open_output(path)", "open_output(other)"),
        WRITE.replace("open_output(path)", "path"),
        WRITE.replace("open_output(path)", "outer(), open_output(path)"),
        WRITE.replace(
            "output.write(template)",
            "output.write(template)\n            notify(path)",
        ),
        WRITE.replace(
            "output.write(template)",
            "output.write(template)\n            success = True",
        ),
        WRITE
            .replace("as output", "as paths")
            .replace("output.write", "paths.write"),
        COLLECT.replace("source.read().splitlines()", "source"),
        COLLECT.replace("source.read().splitlines()", "source.pop()"),
        COLLECT
            .replace("values, records", "values, records, errors")
            .replace("except OSError:", "except errors.pop():"),
        COLLECT.replace("ignored.add(item)", "records.add(item)"),
        COLLECT.replace("pass", "ignored.clear()"),
        COLLECT.replace("set()", "records"),
        COLLECT.replace(
            "select(records, ignored)",
            "select(records, ignored, source)",
        ),
        COLLECT.replace("records):", "records, set):"),
    ] {
        let range = if source.contains("open_output") {
            (3, 6)
        } else {
            (2, 11)
        };
        for finding in analyze(&source, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(op.start > range.1 || op.end < range.0, "{op:?}\n{source}");
            }
        }
    }
}

#[test]
fn an_enclosing_manager_or_finalizer_could_observe_an_incomplete_collection() {
    let (signature, rest) = COLLECT.split_once('\n').unwrap();
    let (loop_body, tail) = rest.split_once("    return").unwrap();
    let body = loop_body
        .lines()
        .map(|s| format!("    {s}\n"))
        .collect::<String>();
    for wrapped in [
        format!("    with outer():\n{body}"),
        format!("    try:\n{body}    finally:\n        audit(ignored)\n"),
    ] {
        let source = format!("{signature}\n{wrapped}    return{tail}");
        for finding in analyze(&source, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert_ne!(op.outputs, ["ignored"], "{op:?}\n{source}");
            }
        }
    }
}

const EDIT: &str = "def publish(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc
";

#[test]
fn move_both_file_contexts_and_keep_the_reload_and_handler_in_the_caller() {
    let direct = EDIT.replace(
        "with unlock(parent(doc.path)):\n            with atomic_write(doc.path) as stream:\n                stream.write",
        "with open(doc.path, 'w') as out:\n            out.write",
    );
    for (source, end, names) in [
        (EDIT, 9, vec!["rendered", "source", "stream"]),
        (&direct, 8, vec!["out", "rendered", "source", "stream"]),
    ] {
        let findings = analyze(source, 1).unwrap();
        let [op] = findings[0].plans[0].as_slice() else {
            panic!("{findings:?}");
        };
        assert_eq!((op.start, op.end), (4, end));
        assert_eq!(op.inputs, ["doc", "policy"]);
        assert_eq!(op.hidden, names);
        assert!(op.outputs.is_empty() && op.mutates.is_empty());
    }
}

#[test]
fn reject_suppressible_reads_escaping_state_and_unrelated_writes() {
    for source in [
        format!("from archive import open\n{EDIT}"),
        EDIT.replace("publish(doc, policy)", "publish(doc, policy, open)"),
        EDIT.replace("open(doc.path", "maybe_open(doc.path"),
        EDIT.replace("prepare(doc)", "source = previous(doc)"),
        EDIT.replace(
            "prepare(doc)",
            "with guard():\n            policy = get_policy()",
        )
        .replace("publish(doc, policy)", "publish(doc)"),
        EDIT.replace("report(doc)", "report(doc, stream)"),
        EDIT.replace("report(doc)", "report(doc, source)"),
        EDIT.replace("doc = reload(doc)", "doc = reload(doc, rendered)"),
        EDIT.replace("render(policy, source)", "render(policy.pop(), source)"),
        EDIT.replace("render(policy, source)", "render(policy, stream)"),
        EDIT.replace("parent(doc.path)", "parent(doc.backup)"),
        EDIT.replace("atomic_write(doc.path)", "atomic_write(doc.backup)"),
        EDIT.replace(
            "as stream:\n                stream.write",
            "as out:\n                stream.write",
        ),
        EDIT.replace("stream.write(rendered)", "stream.write(source)"),
        EDIT.replace(
            "stream.write(rendered)",
            "stream.write(rendered)\n                saved = True",
        ),
    ] {
        let read = source
            .lines()
            .position(|line| line.trim() == "source = stream.read()")
            .unwrap()
            + 1;
        for finding in analyze(&source, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(op.end < read || op.start > read, "{op:?}\n{source}");
            }
        }
    }
}
