//! Related results must earn their shared boundary in the first plan.
use wanna_split::splits::planner::{analyze, render, Operation, Style};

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
