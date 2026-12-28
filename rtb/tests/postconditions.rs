//! A required result of a scan can own its failure path.
use read_that_back::splits::planner::{analyze, Operation};

fn primary(source: &str, start: usize) -> Operation {
    let findings = analyze(source, 1).unwrap();
    findings[0].plans[0]
        .iter()
        .find(|op| op.start == start)
        .unwrap_or_else(|| panic!("{source}\n{findings:?}"))
        .clone()
}

fn reject(source: &str, start: usize, guard: usize) {
    let found = analyze(source, 10).unwrap();
    assert!(
        found
            .iter()
            .flat_map(|f| f.plans.iter().flatten())
            .all(|op| { op.start != start || op.end < guard }),
        "{source}\n{found:?}"
    );
}

const SEARCH: &str = "def assign(tasks, rooms):
    for task in tasks:
        match = None
        for room in rooms:
            free = available(room)
            if free and free.size >= task.size:
                match = free.code
                break
        if not match:
            raise Unavailable(task)
        book(task, match)
";

#[test]
fn a_failed_search_raises_before_the_caller_uses_the_result() {
    for source in [
        SEARCH.to_owned(),
        SEARCH.replace("not match", "match is None"),
    ] {
        let op = primary(&source, 3);
        assert_eq!(op.end, 10);
        assert_eq!(op.inputs, ["rooms", "task"]);
        assert_eq!(op.outputs, ["match"]);
        assert_eq!(op.hidden, ["free", "room"]);
    }
}

#[test]
fn preserve_the_callers_policies_and_reject_unrelated_failure_work() {
    for source in [
        SEARCH.replace("not match", "not match and task.urgent"),
        SEARCH.replace("not match", "not task"),
        SEARCH.replace("raise Unavailable(task)", "continue"),
        SEARCH.replace(
            "raise Unavailable(task)",
            "log(task)\n            raise Unavailable(task)",
        ),
        SEARCH.replace("Unavailable(task)", "Unavailable(rooms.pop())"),
        SEARCH
            .replace("rooms):", "rooms, policy):")
            .replace("Unavailable(task)", "Unavailable(policy)"),
        SEARCH.replace(
            "Unavailable(task)",
            "Unavailable(task)\n        else:\n            log(match)",
        ),
    ] {
        reject(&source, 3, 9);
    }
}

const GROUPS: &str = "def schedule(entries):
    valid = []
    rejected = []
    for entry in entries:
        job = decode(entry)
        if job.ready:
            valid.append(job)
        else:
            rejected.append(entry.id)
    if rejected:
        raise InvalidBatch(sorted(rejected))
    return submit(valid)
";

#[test]
fn an_error_collection_consumed_only_by_the_guard_stays_private() {
    let op = primary(GROUPS, 2);
    assert_eq!(op.end, 11);
    assert_eq!(op.outputs, ["valid"]);
    assert_eq!(op.hidden, ["entry", "job", "rejected"]);
    reject(
        &GROUPS.replace("submit(valid)", "submit(valid, rejected)"),
        2,
        10,
    );
    reject(&GROUPS.replace("submit(valid)", "valid"), 2, 10);
    let paired = GROUPS.replace(
        "return submit(valid)",
        "if not valid:\n        raise EmptyBatch()\n    return submit(valid)",
    );
    assert_eq!(primary(&paired, 2).end, 9);
}

const FALLBACK: &str = "def load(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return publish(label)
";

#[test]
fn checked_derivations_finish_the_fallback_within_its_exception_boundary() {
    let op = primary(FALLBACK, 6);
    assert_eq!(op.end, 19);
    assert_eq!(op.inputs, ["zone"]);
    assert_eq!(op.outputs, ["label"]);
    assert_eq!(
        op.hidden,
        ["first", "reading", "reason", "records", "sensor", "sources"]
    );
}

#[test]
fn the_suffix_must_check_and_consume_the_local_result() {
    for source in [
        FALLBACK.replace("logger.warning(reason)", "logger.warning(zone)"),
        FALLBACK.replace("logger.warning(reason)", "queue.send(reason)"),
        FALLBACK.replace("Missing(reason)", "Missing(zone)"),
        FALLBACK.replace("len(sources)", "len(zone)"),
        FALLBACK.replace("in records}", "in history}"),
        FALLBACK.replace("render(first)", "render(zone)"),
        FALLBACK.replace("min(records)", "records.pop()"),
        FALLBACK.replace("Unknown(zone)", "Unknown(zone, records)"),
        FALLBACK.replace("return publish(label)", "return publish(label, sources)"),
        FALLBACK.replace("load(zone):", "load(zone, len):"),
    ] {
        reject(&source, 6, 11);
    }
}
