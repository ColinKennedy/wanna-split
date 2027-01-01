//! Leave selection in the caller, including enclosing loops and handlers.
use wanna_split::splits::planner::{analyze, render, Operation, Style};

fn only_operation(source: &str, start: usize, end: usize) -> Operation {
    let findings = analyze(source, 3).unwrap();
    let [op] = findings[0].plans[0].as_slice() else {
        panic!("{findings:#?}")
    };
    assert_eq!((op.start, op.end), (start, end), "{findings:#?}");
    op.clone()
}

// A different useful plan is fine. No alternative may propose this
// particular boundary after its dependencies or exits have changed.
fn reject(source: &str, start: usize, variants: &[(&str, &str)]) {
    for &(from, to) in variants {
        let changed = source.replacen(from, to, 1);
        assert_ne!(source, changed);
        let findings = analyze(&changed, 3).unwrap();
        for op in findings.iter().flat_map(|f| f.plans.iter().flatten()) {
            assert_ne!(op.start, start, "{changed}\n{findings:#?}");
        }
    }
}

const UPDATE: &str = r#"def update(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(record)
    else:
        editor.show_current()
    return 0
"#;

#[test]
fn keep_the_transformation_and_reporting_with_the_conditional_write() {
    let op = only_operation(UPDATE, 4, 17);
    assert_eq!(op.inputs, ["editor", "item"]);
    assert!(op.outputs.is_empty() && !op.returns_branch);
    let [save] = op.children.as_slice() else {
        panic!("{op:#?}")
    };
    assert_eq!((save.start, save.end), (10, 17));
    assert_eq!(save.inputs, op.inputs);
    assert_eq!(save.hidden, ["body", "header", "record"]);
    assert!(save.outputs.is_empty());
    let findings = analyze(UPDATE, 1).unwrap();
    assert!(!render(&findings, Style::Caller).contains("Lines 10-17"));
    assert!(render(&findings, Style::Deep).contains("Lines 10-17"));
    reject(
        UPDATE,
        4,
        &[
            ("return 0", "return item"),
            (
                "editor.store.commit(record)",
                "editor.backup.commit(record)",
            ),
            ("commit(record)", "commit(header)"),
            ("header[\"label\"]", "header[\"unrelated\"]"),
            ("editor.report(item.title)", "editor.report(editor.title)"),
            ("editor.report(item)", "return item"),
            (
                "editor.store.commit(record)",
                "editor.store.commit(record)\n        editor.notify()",
            ),
        ],
    );
}

const DISPATCH: &str = r#"def dispatch(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            task.limits = limits
        task.ready
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except OldApi:
            return engine.pool.submit(task.data, route=route, mode=mode)
    return engine.idle()
"#;

#[test]
fn move_all_setup_and_return_both_method_calls() {
    let op = only_operation(DISPATCH, 3, 15);
    assert_eq!(op.inputs, ["engine", "task"]);
    assert_eq!(op.mutates, ["task"]);
    assert!(op.returns_branch && op.outputs.is_empty());
    let text = render(&analyze(DISPATCH, 1).unwrap(), Style::Caller);
    assert!(text.contains("return helper(engine, task)"));
    assert!(text.contains("Pass task directly"));
    reject(
        DISPATCH,
        3,
        &[
            ("return engine.pool.submit", "engine.pool.submit"),
            ("except OldApi:", "except:"),
            ("task.limits = limits", "engine.limits = limits"),
            ("submit(task.data", "submit(engine.data"),
            (
                "submit(task.data, route=route",
                "submit(task.data, route=mode",
            ),
            ("task.ready", "send(task)"),
            (
                "return engine.idle()",
                "    finally:\n            cleanup()\n    return engine.idle()",
            ),
        ],
    );
}

const LOOKUP: &str = r#"def measure(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)
"#;

#[test]
fn the_default_can_stay_in_the_caller_when_failure_preserves_none() {
    let op = only_operation(LOOKUP, 8, 15);
    assert_eq!(op.inputs, ["source"]);
    assert_eq!(op.outputs, ["amount"]);
    assert_eq!(op.hidden, ["key"]);
    assert!(op.fallback_none && !op.returns_branch);
    let text = render(&analyze(LOOKUP, 1).unwrap(), Style::Ranges);
    assert!(text.contains("amount or None"));
    reject(
        LOOKUP,
        8,
        &[
            ("amount = None", "amount = 0"),
            ("source = source.unpack()", "amount = source.size"),
            ("source = source.unpack()", "del amount"),
            (
                "source = source.unpack()",
                "for amount in source.records:\n            pass",
            ),
            ("source.cached", "(amount := source.cached)"),
            ("source.available", "(amount := source.available)"),
            ("lookup(key)", "lookup(key, amount)"),
            ("pass", "amount = source.fallback"),
            (
                "except (NotFound, Unsupported):",
                "except NotFound as amount:",
            ),
            ("warn(\"stale\")", "return 0"),
            ("warn(\"stale\")", "warn(amount)"),
            ("source.key()", "source.key(); touch(source)"),
        ],
    );
}
