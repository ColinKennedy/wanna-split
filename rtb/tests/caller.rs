//! A useful helper leaves another meaningful step in its caller.
use read_that_back::splits::planner::analyze;

#[test]
fn keep_independent_argument_rules_next_to_plain_field_copies() {
    let src = r#"def configure(owner, repetitions, **options):
    if not isinstance(repetitions, int):
        raise TypeError()
    if repetitions < 1:
        raise ValueError()
    if any(k in options for k in ("name", "id")):
        raise ValueError()
    owner.count = repetitions
    owner.options = options
"#;
    assert!(analyze(src, 3).unwrap().is_empty());
    let workflow = src.replace("owner.options = options", "owner.initialize(options)");
    let findings = analyze(&workflow, 1).unwrap();
    assert!(findings[0].plans[0][0].checks);
}

fn stays_inline(source: &str) {
    let findings = analyze(source, 10).unwrap();
    assert!(findings.is_empty(), "{source}\n{findings:?}");
}

const SEND: &str = "def send(events):
    'Keep the original subscriptions for this batch.'
    local = list(LOCAL)
    remote = list(REMOTE)
    for event in events:
        label = format_label(event)
        if event.owner in local:
            deliver(label)
        elif event.owner in remote:
            queue(label)
";

#[test]
fn neither_one_snapshot_nor_both_justify_moving_the_entire_dispatch() {
    stays_inline(SEND);
    stays_inline(
        &SEND
            .replace("list(LOCAL)", "tuple(LOCAL)")
            .replace("list(REMOTE)", "set(REMOTE)"),
    );
    stays_inline(&SEND.replace("list(LOCAL)", "LOCAL"));
}

#[test]
fn a_real_step_before_or_after_dispatch_can_still_justify_a_loop_helper() {
    for source in [
        SEND.replace("list(LOCAL)", "collect_local(LOCAL)"),
        SEND.replace("list(LOCAL)", "list(select(LOCAL))"),
        SEND.replace(
            "local = list(LOCAL)",
            "start_batch()\n    local = list(LOCAL)",
        ),
        format!("{SEND}    commit_batch()\n"),
        format!("list = load\n{SEND}"),
    ] {
        let found = analyze(&source, 1).unwrap();
        assert!(!found.is_empty(), "{source}");
        assert!(found[0].plans[0].iter().any(|op| op.outputs.is_empty()));
    }
}

const VALIDATED: &str = "def normalize(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result
";

#[test]
fn a_raising_guard_and_repackaging_do_not_justify_delegating_the_whole_job() {
    for ending in [
        "result",
        "dict(result)",
        "list(result)",
        "tuple(result)",
        "set(result)",
    ] {
        stays_inline(&VALIDATED.replace("return result", &format!("return {ending}")));
    }
}

#[test]
fn a_decision_record_or_calculation_in_the_return_can_justify_a_helper() {
    for ending in [
        "result or default()",
        "{'values': result, 'allowed': sorted(allowed)}",
        "result['price'] * result['quantity']",
        "separator.join(result)",
        "(result, allowed)",
    ] {
        let source = VALIDATED.replace("return result", &format!("return {ending}"));
        let findings = analyze(&source, 1).unwrap();
        let op = &findings[0].plans[0][0];
        assert_eq!((op.start, op.end), (4, 9), "{source}");
    }
}

#[test]
fn a_plain_tuple_of_both_outputs_only_forwards_them() {
    let source = "def details(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']
    return name, version
";
    let findings = analyze(source, 10).unwrap();
    let operations: Vec<_> = findings
        .iter()
        .flat_map(|f| f.plans.iter().flatten())
        .collect();
    assert!(operations
        .iter()
        .all(|op| op.outputs != ["name", "version"]));
    assert!(operations.iter().any(|op| op.outputs == ["document"]));

    for packing in [
        "Record(name=name, version=version)",
        "Record(version=version, name=name)",
    ] {
        let code = source.replace("return name, version", &format!("return {packing}"));
        let found = analyze(&code, 10).unwrap();
        assert!(found[0].plans.iter().flatten().all(|o| o.outputs.len() < 2));
    }
    for decision in [
        "Record(name=name, version=normalize(version))",
        "Record(name=name, version=version, path=package.path)",
    ] {
        let code = source.replace("return name, version", &format!("return {decision}"));
        let found = analyze(&code, 10).unwrap();
        assert!(found[0]
            .plans
            .iter()
            .flatten()
            .any(|o| o.outputs.len() == 2));
    }
}

#[test]
fn leaving_one_receiver_lookup_does_not_justify_unpacking_and_repacking_a_pair() {
    let source = "def labels(obj, include):
    meta = obj.metadata()
    tag = Kind.TAG
    link = Kind.LINK
    titles = []
    urls = []
    for entry in meta.entries():
        if entry.kind == tag and not include:
            continue
        titles.append(entry.title)
        urls.append(entry.url if entry.kind == link else None)
    return titles, urls
";
    stays_inline(source);
    for setup in [
        "obj.metadata() if include else fallback()",
        "obj.metadata()\n    if not meta:\n        raise ValueError()",
    ] {
        let source = source.replace("obj.metadata()", setup);
        let findings = analyze(&source, 10).unwrap();
        assert!(findings[0]
            .plans
            .iter()
            .flatten()
            .any(|op| op.outputs == ["titles", "urls"]));
    }
}

#[test]
fn neither_the_whole_summary_nor_a_prefix_of_the_same_appends_is_a_step() {
    let source = "def summarize(label, result):
    'One line per result.'
    parts = [label]
    target = result.get('target')
    if target:
        name = target.get('name') or target.get('class')
        parts.append(name)
    for key in ('method', 'sizes', 'value'):
        if key in result:
            parts.append(f'{key}={result[key]}')
    if result.get('items'):
        parts.append(str(result['items']))
    if result.get('pending'):
        parts.append('pending')
    return ' '.join(parts)
";
    stays_inline(source);
}

const BULLETIN: &str = "def announce(events, channel):
    'Report the available events.'
    labels = []
    for event in events:
        if event.hidden:
            continue
        kind = event.kind
        name = event.name
        labels.append(f'{kind} {name}')
    if not labels:
        labels.append('empty')
";

#[test]
fn a_single_delivery_call_does_not_justify_moving_the_entire_report() {
    for ending in [
        "channel.out.send(' | '.join(labels))",
        "deliver(labels)",
        "channel.write(tuple(labels))",
    ] {
        stays_inline(&format!("{BULLETIN}    {ending}\n"));
    }
}

#[test]
fn keep_a_report_step_when_the_caller_does_more_than_forward_it() {
    for ending in [
        "channel.out.send(labels, timestamp())",
        "channel.out.send(labels, style=mode)",
        "channel.out.send(separator.join(labels))",
        "channel.out.send([label for label in labels if visible(label)])",
        "channel.pick().send(labels)",
        "channel.out.send(labels)\n    channel.flush()",
        "channel.events = {event: tag for event, tag in channel.events.items() if tag in labels}",
    ] {
        let source = format!("{BULLETIN}    {ending}\n");
        let findings = analyze(&source, 10).unwrap();
        assert!(
            findings
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .any(|op| (op.start, op.end) == (3, 11)),
            "{source}\n{findings:?}"
        );
    }
}

#[test]
fn a_delivery_call_can_finish_an_earlier_workflow() {
    let body = BULLETIN.replace("'Report the available events.'", "channel.prepare(events)");
    let source = format!("{body}    channel.out.send(' | '.join(labels))\n");
    let findings = analyze(&source, 10).unwrap();
    assert!(
        findings
            .iter()
            .flat_map(|f| f.plans.iter().flatten())
            .any(|op| (op.start, op.end) == (3, 11)),
        "{findings:?}"
    );
}

#[test]
fn a_second_loop_should_not_need_a_detail_of_the_first_to_finish_the_object() {
    let source = "def colors(dark):
    palette = Palette()
    if dark:
        base, text, muted = 'black', 'white', 'gray'
    else:
        base, text, muted = 'white', 'black', 'silver'
    for role, color in (('base', base), ('text', text)):
        palette.set(role, Color(color))
    for role in ('text', 'button'):
        palette.set('disabled', role, Color(muted))
    return palette
";
    stays_inline(source);
}

#[test]
fn wrapping_an_input_in_a_singleton_and_freezing_the_output_is_only_setup() {
    let source = "def slots(items):
    items = (items,) if isinstance(items, Row) else items
    found = set()
    for item in items:
        for field in item.fields:
            found.update(parse(field))
    return frozenset(found)
";
    stays_inline(source);
    stays_inline(&source.replace("(items,)", "[items]"));
    let policy = source.replace(
        "(items,) if isinstance(items, Row)",
        "visible(items) if limited()",
    );
    assert!(!analyze(&policy, 1).unwrap().is_empty());
}

#[test]
fn an_assertion_does_not_justify_a_lookup_helper_inside_a_simple_loop() {
    let source = "def pins(data):
    out = []
    for entry in data:
        target = lookup(entry['target'])
        assert target is not None
        out.append(Pin(target, entry['scope']))
    return tuple(out)
";
    stays_inline(source);
    let checked = source.replace(
        "assert target is not None",
        "if target is None:\n            raise ValueError('missing target')",
    );
    let findings = analyze(&checked, 1).unwrap();
    assert_eq!(findings[0].plans[0][0].outputs, ["target"]);
}

#[test]
fn a_pair_repacked_after_one_direct_conversion_still_needs_a_real_caller() {
    let source = "def table(entries):
    missing = []
    loaded = []
    seen = set()
    for entry in entries:
        if not valid(entry):
            missing.append(entry)
            continue
        detail = fetch(entry)
        if detail.id in seen:
            continue
        seen.add(detail.id)
        loaded.append(detail)
    rows = format_rows(loaded)
    return Table(rows=rows, missing=missing)
";
    stays_inline(source);
    for change in [
        source.replace("format_rows(loaded)", "format_rows(loaded, order=order())"),
        source.replace("format_rows(loaded)", "format_rows(loaded) if show else []"),
        source.replace("missing=missing)", "missing=missing, total=len(entries))"),
    ] {
        assert!(!analyze(&change, 1).unwrap().is_empty(), "{change}");
    }
}

#[test]
fn do_not_separate_two_identical_destructive_reads_just_to_deliver_the_result() {
    let source = "def consume(reader):
    data = reader.queue.pop()
    kind = reader.queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    reader.send(result)
";
    for method in ["pop()", "popleft()", "pop(0)"] {
        stays_inline(&source.replace("pop()", method));
    }
    stays_inline(
        &source
            .replace("reader.queue", "queue")
            .replace("data =", "queue = reader.queue\n    data ="),
    );
    for change in [
        source.replacen("queue.pop()", "other.pop()", 1),
        source.replacen("pop()", "pop(0)", 1),
        source.replace("pop()", "peek()"),
        source.replace("reader.send(result)", "reader.send(result, now())"),
        source.replace("data =", "reader.prepare()\n    data ="),
    ] {
        assert!(!analyze(&change, 10).unwrap().is_empty(), "{change}");
    }
}

#[test]
fn a_pair_converted_item_by_item_needs_another_step_in_the_caller() {
    let source = "def group(source):
    'Assign a position to every item.'
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), len(groups)
";
    for variant in [
        source.to_owned(),
        source.replace(
            "normalize(positions), len(groups)",
            "len(groups), normalize(positions)",
        ),
    ] {
        let found = analyze(&variant, 10).unwrap();
        let mut operations = found[0].plans.iter().flatten();
        assert!(operations.clone().all(|op| op.outputs.len() < 2));
        assert!(operations.any(|op| op.outputs == ["ids"]));
    }
    for change in [
        source.replace("normalize(positions)", "normalize(positions, groups)"),
        source.replace("normalize(positions)", "groups(positions)"),
        source.replace("len(groups)", "len(groups) + 1"),
        source.replace("len(groups)", "count(groups, distinct=True)"),
        source.replace("categories =", "source.prepare()\n    categories ="),
    ] {
        let found = analyze(&change, 10).unwrap();
        assert!(
            found
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .any(|op| op.outputs.len() == 2),
            "{change}\n{found:?}"
        );
    }
}
