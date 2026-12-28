//! Check the boundary between preparing records and dispatching batches.
use read_that_back::splits::planner::{analyze, render, Operation, Style};

fn assert_delivery(op: &Operation, inputs: [&str; 4], locals: [&str; 2]) {
    assert!(op.outputs.is_empty() && !op.checks, "{op:?}");
    assert_eq!(op.inputs.len(), 4);
    for name in inputs {
        assert!(
            op.inputs.iter().any(|s| s == name),
            "Missing {name} in {op:?}"
        );
    }
    for name in locals {
        assert!(
            op.hidden.iter().any(|s| s == name),
            "Missing {name} in {op:?}"
        );
    }
}

#[test]
fn alerts_keep_the_empty_guard_and_count_in_the_caller() {
    let source = include_str!("../../experiments/cases/alerts/source.py");
    let findings = analyze(source, 1).unwrap();
    let plan = &findings[0].plans[0];
    assert_eq!(plan.len(), 3, "{plan:?}");
    assert_eq!(plan[0].outputs, ["endpoint"]);
    assert_eq!(plan[1].outputs, ["lines"]);
    assert!(plan[1].end < 21);
    let delivery = &plan[2];
    assert_eq!((delivery.start, delivery.end), (23, 26));
    assert_eq!(delivery.hidden, ["chunk", "limit", "start"]);
    assert_delivery(
        delivery,
        ["endpoint", "lines", "config", "send"],
        ["start", "chunk"],
    );
    for style in [Style::Review, Style::Deep] {
        let message = render(&findings, style);
        assert!(message.contains(
            "Lines 23-26: (config, endpoint, lines, send) -> call for side effects in place"
        ));
    }
}

#[test]
fn a_second_lint_of_the_partly_extracted_caller_only_finds_delivery() {
    let caller = |delivery: &str| {
        format!(
            "def send_alerts(batch, config, send):
    endpoint = _resolve_endpoint(batch, config)
    lines = _collect_alert_lines(batch, config)

    if not lines:
        return 0

    {delivery}
    return len(lines)
"
        )
    };
    let source = caller(
        r#"limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start : start + limit]
        send(endpoint, "\n".join(chunk))"#,
    );
    let findings = analyze(&source, 1).unwrap();
    let plan = &findings[0].plans[0];
    assert_eq!(plan.len(), 1);
    assert_eq!((plan[0].start, plan[0].end), (8, 11));
    assert!(plan[0].children.is_empty());
    assert_eq!(plan[0].hidden, ["chunk", "limit", "start"]);

    let with_helper = caller("_send_in_chunks(endpoint, lines, config, send)");
    assert!(analyze(&with_helper, 3).unwrap().is_empty());
}

#[test]
fn explicit_callback_survives_as_the_fourth_input_after_renaming() {
    let source = "def publish(records, width, queue, emit):
    if not records:
        return 0
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        emit(queue, group)
    return len(records)
";
    let findings = analyze(source, 1).unwrap();
    assert_eq!(findings.len(), 1);
    let plan = &findings[0].plans[0];
    assert_eq!(plan.len(), 1);
    assert_eq!((plan[0].start, plan[0].end), (4, 6));
    assert_delivery(
        &plan[0],
        ["records", "queue", "width", "emit"],
        ["offset", "group"],
    );
}

#[test]
fn four_data_inputs_do_not_qualify_as_a_callback() {
    let source = "def publish(records, width, queue, options):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        publish_batch(queue, group, options)
    return len(records)
";
    assert!(analyze(source, 3).unwrap().is_empty());
}

#[test]
fn five_inputs_are_still_too_many_even_with_a_callback() {
    let source = "def publish(records, width, queue, options, emit):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        emit(queue, group, options)
    return len(records)
";
    assert!(analyze(source, 3).unwrap().is_empty());
}

#[test]
fn emitting_does_not_excuse_shared_mutation() {
    let source = "def publish(records, width, pending, emit):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        pending.append(group)
        emit(group)
    return len(pending)
";
    assert!(analyze(source, 3).unwrap().is_empty());
}

#[test]
fn discarded_local_calculations_are_not_a_delivery_step() {
    let source = "def inspect(records, width):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
    return len(records)
";
    assert!(analyze(source, 3).unwrap().is_empty());
}

#[test]
fn a_fourth_parameter_must_only_be_called_and_receive_the_loops_work() {
    for expression in [
        "emit(queue, emit, group)",
        "emit(queue)",
        "publish_batch(queue, emit(group))",
        "emit(queue, group)\n        audit(queue, group)",
        "emit(queue, group)\n        queue = group",
    ] {
        let source = format!(
            "def publish(records, width, queue, emit):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        {expression}
    return len(records)
"
        );
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

#[test]
fn a_callback_cannot_raise_the_cap_for_an_ordinary_value_producer() {
    let source = "def total(items, rate, discount, round_value):
    subtotal = sum(items)
    adjusted = subtotal * rate - discount
    cost = round_value(adjusted)
    return receipt(cost)
";
    assert!(analyze(source, 3).unwrap().is_empty());
}

#[test]
fn an_effect_in_the_else_clause_does_not_make_the_loop_body_useful() {
    let source = "def inspect(records, width):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
    else:
        done()
    return len(records)
";
    assert!(analyze(source, 3).unwrap().is_empty());
}

const DELIVERY: &str = "def publish(records, destination):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
    return len(records)
";

#[test]
fn keep_a_private_exception_with_the_delivery_loop() {
    let findings = analyze(DELIVERY, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (4, 9));
    assert_eq!(op.inputs, ["destination", "records"]);
    assert_eq!(op.hidden, ["error", "item", "payload"]);
    assert!(op.outputs.is_empty());

    let nested = "def publish(records, destination):
    if not records:
        return 0
    batches = records.batches
    for batch in batches:
        for item in batch:
            try:
                send(destination, item)
            except OSError as problem:
                warn(item, problem.errno, problem)
    return len(records)
";
    let findings = analyze(nested, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (4, 10));
    assert!(op.hidden.iter().any(|name| name == "problem"));
}

#[test]
fn a_dispatch_loop_cannot_hide_a_deletion_or_clear_another_binding() {
    for source in [
        DELIVERY.replace(
            "warn(item, error)",
            "warn(item, error)\n            del error",
        ),
        DELIVERY.replace(
            "warn(item, error)",
            "warn(item, error)\n        del payload",
        ),
        DELIVERY.replace(
            "warn(item, error)",
            "warn(item, error)\n        report(error)",
        ),
        DELIVERY.replace(
            "payload = encode(item)",
            "error = None\n        payload = encode(item)",
        ),
        DELIVERY.replace("records, destination", "records, destination, error"),
        DELIVERY
            .replace("records, destination", "records, destination, error")
            .replace("return len(records)", "return error"),
        DELIVERY.replace(
            "return len(records)",
            "def status():\n        return error\n    return status",
        ),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}
