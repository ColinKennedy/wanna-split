//! Related results must earn their shared boundary in the first plan.
use read_that_back::splits::planner::{analyze, render, Operation, Style};

fn first(source: &str) -> Operation {
    let findings = analyze(source, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("{findings:?}\n{source}")
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}\n{source}")
    };
    op.clone()
}

fn reject(source: &str, rejected: impl Fn(&Operation) -> bool) {
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(!rejected(op), "{op:?}\n{source}");
        }
    }
}

const RESERVE: &str = "def reserve(team, strict, tags):
    if any(value in tags for value in ['closed', 'draft']):
        raise Unavailable(team)
    import codes
    import tokens
    try:
        quota = defaults(team)
    except Missing:
        quota = None
    options = DEFAULT
    if strict:
        options |= VERIFY
    while True:
        key = tokens.issue(team)
        try:
            booking = claim(key, options, quota)
            break
        except Occupied as failure:
            if failure.reason == codes.RETRY:
                continue
            raise
    if quota is not None:
        apply(key, quota)
    return deliver(booking, key, team)
";

#[test]
fn successful_retry_keeps_local_imports_and_completes_the_winning_attempt() {
    for source in [RESERVE.to_owned(), RESERVE.replace("any(", "all(")] {
        let op = first(&source);
        assert_eq!((op.start, op.end), (4, 23));
        assert_eq!(op.inputs, ["strict", "team"]);
        assert_eq!(
            op.hidden,
            ["codes", "failure", "options", "quota", "tokens"]
        );
        assert_eq!(op.outputs, ["booking", "key"]);
    }
}

#[test]
fn clearing_an_exception_target_must_not_restore_a_live_argument() {
    let source = RESERVE
        .replace("team, strict, tags", "team, strict, tags, original")
        .replace("except Missing:", "except Missing as original:")
        .replace("booking, key, team", "booking, key, team, original");
    reject(&source, |op| op.start <= 8 && op.end >= 9);
    // An exception confined to its handler should still move with the retry.
    let private = RESERVE.replace("except Missing:", "except Missing as failure:");
    let op = first(&private);
    assert_eq!((op.start, op.end), (4, 23));
}

#[test]
fn a_guarded_action_must_finish_the_same_attempt_using_its_private_option() {
    for source in [
        RESERVE.replace("claim(key", "claim(team"),
        RESERVE.replace("options, quota", "options, None"),
        RESERVE.replace("apply(key", "apply(team"),
        RESERVE.replace("if quota is not None", "if strict"),
        RESERVE.replace("continue", "break"),
        RESERVE.replace(
            "apply(key, quota)",
            "apply(key, quota)\n        audit(team)",
        ),
    ] {
        reject(&source, |op| op.end >= 23 && op.outputs.len() == 2);
    }
}

#[test]
fn the_earlier_generator_must_be_a_temporary_consumed_by_the_real_builtin() {
    for source in [
        format!("from testing import store as any\n{RESERVE}"),
        RESERVE.replace("tags):", "tags, any):"),
        RESERVE.replace("if any(", "all = store\n    if all("),
        RESERVE.replace("if any(", "if store("),
        RESERVE.replace("value in tags", "(valid := value in tags)"),
        RESERVE.replace("['closed', 'draft']", "['open', current()]"),
    ] {
        reject(&source, |_| true);
    }
}

const BILL: &str = "def bill(service, batch):
    pending = [*batch.local, *(entry.item for entry in batch.foreign)]
    base, title = service.prepare(batch.main, pending)
    labels = []
    prices = []
    charges = []
    for index, row in enumerate(batch.local):
        price, note = service.prepare(row, pending[index + 1:])
        labels.append(note)
        prices.append(price)
    for index, entry in enumerate(batch.foreign, start=len(batch.local)):
        price, note = service.prepare(entry.item, pending[index + 1:])
        charges.append(price)
        labels.append(note)
    caption = render(title, labels)
    invoice = total(base, prices, charges)
    price = service.save(invoice)
    owner = service.user(price)
    message = describe(owner, caption)
    return price, message
";

#[test]
fn parallel_accumulators_finish_together_before_the_caller_saves_the_result() {
    let op = first(BILL);
    assert_eq!((op.start, op.end), (2, 16));
    assert_eq!(op.inputs, ["batch", "service"]);
    assert_eq!(op.outputs, ["caption", "invoice"]);
    assert!(op.hidden.iter().any(|n| n == "pending"));
    assert!(!op.hidden.iter().any(|n| n == "price"));
}

#[test]
fn list_expansion_does_not_exempt_stored_generators_or_hidden_reads() {
    for source in [
        BILL.replace("*(entry.item", "(entry.item"),
        BILL.replace("entry.item for", "entry.item + batch.extra for"),
        BILL.replace("entry.item for", "(price := entry.item) for"),
        BILL.replace("in batch.foreign)", "in batch.foreign if service.active)"),
    ] {
        reject(&source, |_| true);
    }
    let unrelated = BILL.replace("render(title, labels)", "render(batch.caption)");
    reject(&unrelated, |op| op.outputs == ["caption", "invoice"]);
}

const ROUTE: &str = "def route(payload):
    family = identify(payload)
    if family in registry:
        packet = registry[family](payload)
    elif payload.available:
        packet = payload.read()
    else:
        raise BadPacket(payload)
    packet = (tuple(packet) + (None,) * 5)[:5]
    kind, rows, meta, samples, flags = packet
    rows = tuple(rows)
    if meta is None:
        meta = {}
    if samples is not None:
        samples = tuple(samples)
    if flags is not None:
        flags = frozenset(flags)
    if kind.compressed:
        return compress(rows, meta, samples, flags)
    return write(kind, rows, meta, samples, flags)
";

#[test]
fn the_result_of_one_selection_keeps_its_unpack_order_and_all_its_normalizations() {
    let op = first(ROUTE);
    assert_eq!((op.start, op.end), (2, 17));
    assert_eq!(op.inputs, ["payload"]);
    assert_eq!(op.hidden, ["family", "packet"]);
    assert_eq!(op.outputs, ["kind", "rows", "meta", "samples", "flags"]);
    let rendered = render(&analyze(ROUTE, 1).unwrap(), Style::Review);
    assert!(rendered.contains("original unpacking order"));
    let smaller = ROUTE
        .replace(
            "    if flags is not None:\n        flags = frozenset(flags)\n",
            "",
        )
        .replace(", flags", "")
        .replace('5', "4");
    assert_eq!(first(&smaller).outputs, ["kind", "rows", "meta", "samples"]);
}

#[test]
fn unrelated_results_or_cross_field_updates_are_not_a_normalized_record() {
    for source in [
        ROUTE.replace(
            "meta, samples, flags = packet",
            "meta, samples = packet\n    flags = options()",
        ),
        ROUTE.replace("tuple(rows)", "tuple(samples)"),
        ROUTE.replace("if meta is None", "if rows is None"),
        ROUTE.replace("frozenset(flags)", "get_flags()"),
        ROUTE.replace("if kind.compressed:", "if rows:"),
        ROUTE.replace(
            "packet = payload.read()",
            "audit(payload)\n        packet = payload.read()",
        ),
    ] {
        reject(&source, |op| op.outputs.len() > 3);
    }
}

const COLLECT: &str = "def collect(device, channel):
    events = []
    pending = 0
    sample = device.read(pending)
    while sample is not None:
        if sample.tagged:
            events.append(device.group(pending))
            device.consume(pending)
            pending = 0
            events.append(device.decode(channel))
        else:
            pending += 1
        sample = device.read(pending)
    if pending:
        events.append(device.group(pending))
        device.consume(pending)
        pending = 0
    if not events:
        raise Incomplete(sample, device.state())
    return publish(events)
";

#[test]
fn a_final_flush_returns_the_observation_already_made_for_the_error() {
    let op = first(COLLECT);
    assert_eq!((op.start, op.end), (2, 17));
    assert_eq!(op.inputs, ["channel", "device"]);
    assert_eq!(op.outputs, ["events", "sample"]);
    assert_eq!(op.hidden, ["pending"]);
    assert_eq!(op.mutates, ["device"]);
    let rendered = render(&analyze(COLLECT, 1).unwrap(), Style::Review);
    assert!(rendered.contains("Pass device directly"));
}

#[test]
fn an_incomplete_or_different_flush_cannot_hide_the_counter() {
    for source in [
        COLLECT.replacen("device.read(pending)", "device.read(0)", 1),
        COLLECT.replacen("device.consume(pending)", "device.consume(1)", 1),
        COLLECT.replace("if pending:", "if channel:"),
        COLLECT.replace("if sample.tagged:", "if device.active:"),
        COLLECT.replace("sample is not None", "sample is not None and channel.pop()"),
        COLLECT.replace("sample.tagged", "sample.tagged and channel.flags.pop()"),
        COLLECT.replace("decode(channel)", "decode(channel.pop())"),
        COLLECT.replace("pending += 1", "pending = 1"),
        COLLECT.replace("events = []", "events = device.events"),
        COLLECT.replace(
            "        pending = 0\n    if not events:",
            "        device.notify()\n    if not events:",
        ),
    ] {
        reject(&source, |op| op.outputs == ["events", "sample"]);
    }
}
