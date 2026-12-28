//! Mutations belong to one operation only when its inputs and effects stay visible.
use read_that_back::splits::planner::{analyze, render, Style};

fn no_mutation(source: &str) {
    for finding in analyze(source, 3).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.mutates.is_empty(), "{op:?}\n{source}");
        }
    }
}

const TRANSFER: &str = "def copy(source):
    with source.checkout() as path:
        extra = None
        with tolerate(ValueError):
            extra = optional_log()
        main = create_log()
        limit = 64
        with path.stream() as incoming:
            while True:
                part = incoming.next_part(limit)
                if not part:
                    break
                if extra:
                    extra.record(part)
                main.record(part)
        return main.finalize(), extra
";

#[test]
fn one_read_feeds_the_same_two_consumers_without_escaping_the_outer_resource() {
    let found = analyze(TRANSFER, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (7, 15));
    assert_eq!(op.inputs, ["extra", "main", "path"]);
    assert_eq!(op.mutates, ["extra", "main"]);
    assert_eq!(op.hidden, ["incoming", "limit", "part"]);
    assert!(op.outputs.is_empty());
}

#[test]
fn a_suppressed_binding_or_unrelated_second_effect_must_stay_visible() {
    for source in [
        TRANSFER.replace("        extra = None\n", ""),
        TRANSFER.replace("extra = None", "if enabled:\n            extra = None"),
        TRANSFER.replace("main.record(part)", "main.finalize(part)"),
        TRANSFER.replace("extra.record(part)", "extra.record(other)"),
        TRANSFER.replace("if extra:", "if enabled:"),
        TRANSFER.replace("next_part(limit)", "next_part(source.rate)"),
        TRANSFER.replace("path.stream()", "path.pop()"),
        TRANSFER.replace("next_part(limit)", "pop(limit)"),
        TRANSFER.replace("return main.finalize()", "return part, main.finalize()"),
    ] {
        no_mutation(&source);
    }
}

const OPTIONS: &str = "def connect(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)
";

#[test]
fn move_validation_and_rewrites_instead_of_just_the_error_text() {
    let found = analyze(OPTIONS, 1).unwrap();
    let [op] = found[0].plans[0].as_slice() else {
        panic!("{found:?}");
    };
    assert_eq!((op.start, op.end), (3, 16));
    assert_eq!(op.inputs, ["settings"]);
    assert_eq!(op.mutates, ["settings"]);
    assert!(op.outputs.is_empty() && op.children.is_empty());
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        assert!(render(&found, style).contains("Pass settings directly"));
    }
    let json = serde_json::to_value(&found).unwrap();
    assert_eq!(json[0]["plans"][0][0]["mutates"][0], "settings");
}

#[test]
fn keep_unrelated_work_and_escaping_or_replaced_bindings_out_of_mapping_updates() {
    for source in [
        OPTIONS.replace("entry.hex()", "default()"),
        OPTIONS.replace("entry.hex()", "convert(entry, defaults.pop())"),
        OPTIONS.replace(
            "raise LookupError(field)",
            "raise LookupError(field, errors.pop())",
        ),
        OPTIONS.replace("settings[field] =", "registry[field] ="),
        OPTIONS.replace("settings.pop('token')", "settings.pop('port')"),
        OPTIONS.replace("encode(token)", "encode(field)"),
        OPTIONS.replace("encode(token)", "encode(token, keys.popitem())"),
        OPTIONS.replace("token = ", "audit()\n            token = "),
        OPTIONS.replace(
            "token = ",
            "settings = settings.copy()\n            token = ",
        ),
        OPTIONS.replace("token = ", "alias = settings\n            token = "),
        OPTIONS.replace("token = ", "del settings['auth']\n            token = "),
        OPTIONS.replace(
            "if local(address):",
            "report(detail)\n    if local(address):",
        ),
        OPTIONS.replace(
            "if local(address):",
            "report(types)\n    if local(address):",
        ),
    ] {
        no_mutation(&source);
    }
}

const ENTRIES: &str = "def read(reader, registry):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table
";

#[test]
fn keep_a_sentinel_loop_after_publication_and_before_the_final_read() {
    let found = analyze(ENTRIES, 1).unwrap();
    let [create, fill] = found[0].plans[0].as_slice() else {
        panic!("{found:?}");
    };
    assert_eq!((create.start, create.end), (2, 6));
    assert_eq!((fill.start, fill.end), (8, 15));
    assert_eq!(fill.inputs, ["reader", "table"]);
    assert_eq!(fill.hidden, ["cell", "column"]);
    assert_eq!(fill.mutates, ["table"]);
    assert!(fill.outputs.is_empty());
}

#[test]
fn one_append_must_receive_the_dependent_results_of_the_same_read() {
    for source in [
        ENTRIES.replace("table, column", "table, None"),
        ENTRIES.replace("table, column", "registry, column"),
        ENTRIES.replace("table, column", "table, transform(column)"),
        ENTRIES.replace("reader.done", "foreign.done"),
        ENTRIES.replace("reader.done(Stop)", "reader.done(reader.flags.popleft())"),
        ENTRIES.replace("table, None", "table, reader.defaults.pop()"),
        ENTRIES.replace("table, column)", "table, column, key=reader.keys.pop())"),
        ENTRIES.replace("reader.parse(table, column)", "other.parse(table, column)"),
        ENTRIES.replace("column, cell", "column, column"),
        ENTRIES.replace("table.entries.append", "registry.entries.append"),
        ENTRIES.replace("cell = reader", "publish(column)\n        cell = reader"),
        ENTRIES.replace(
            "end = reader.next()",
            "else:\n        finalize()\n    end = reader.next()",
        ),
        ENTRIES.replace("return table", "return table, cell"),
    ] {
        no_mutation(&source);
    }
}

const HISTORY: &str = "def record(meter, key, change):
    with meter.guard:
        stream = meter.by_key[key]
        stream.count += change
        now = meter.read()
        limit = now - meter.window
        samples = stream.samples
        drop = samples.popleft
        while samples and samples[0].instant < limit:
            drop()
        if change > 0:
            samples.append(Reading(now, change))
        if stream.count >= stream.goal and stream.done is None:
            stream.done = stream.elapsed
    meter.notify()
";

#[test]
fn keep_the_independent_completion_check_in_the_protected_update() {
    let found = analyze(HISTORY, 1).unwrap();
    let [op] = found[0].plans[0].as_slice() else {
        panic!("{found:?}");
    };
    assert_eq!((op.start, op.end), (5, 14));
    assert_eq!(op.inputs, ["change", "meter", "stream"]);
    assert_eq!(op.hidden, ["drop", "limit", "now", "samples"]);
    assert_eq!(op.mutates, ["stream"]);
    assert!(op.outputs.is_empty());
}

#[test]
fn direct_removal_needs_neither_an_alias_nor_a_final_transition() {
    let shorter = HISTORY
        .replace("        drop = samples.popleft\n", "")
        .replace("drop()", "samples.popleft()")
        .replace("        if stream.count >= stream.goal and stream.done is None:\n            stream.done = stream.elapsed\n", "");
    let found = analyze(&shorter, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (5, 11));
    assert_eq!(op.mutates, ["stream"]);
    assert_eq!(op.hidden, ["limit", "now", "samples"]);
}

#[test]
fn preserve_the_context_barrier_for_unrelated_or_escaping_work() {
    for source in [
        HISTORY.replace("samples.popleft", "stream.other.popleft"),
        HISTORY.replace("meter.read()", "meter.pop()"),
        HISTORY.replace("samples.append", "meter.samples.append"),
        HISTORY.replace("stream.done =", "meter.done ="),
        HISTORY.replace("stream.done =", "stream.other ="),
        HISTORY.replace("stream.count >=", "meter.count >="),
        HISTORY.replace("stream.count >=", "publish() and stream.count >="),
        HISTORY.replace("samples[0].instant", "meter.instant"),
        HISTORY.replace("samples[0].instant", "samples.pop().instant"),
        HISTORY.replace("change > 0", "change > 0 and meter.reset()"),
        HISTORY.replace("stream.elapsed", "meter.elapsed"),
        HISTORY.replace("meter.notify()", "meter.notify(now)"),
        HISTORY.replace("drop()", "drop()\n            publish()"),
        HISTORY.replace("Reading(now, change)", "Reading(now, key)"),
        HISTORY.replace(
            "Reading(now, change)",
            "Reading(now, change, meter.clear())",
        ),
        HISTORY
            .replace(
                "stream = meter.by_key[key]",
                "if key:\n            stream = meter.by_key[key]",
            )
            .replace("        stream.count += change\n", ""),
        HISTORY.replace("drop()", "with extra():\n                drop()"),
    ] {
        no_mutation(&source);
    }
}
