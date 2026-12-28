//! Leave selection in the caller, including enclosing loops and handlers.
use read_that_back::splits::planner::{analyze, render, Operation, Style};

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

#[test]
fn a_single_report_and_one_protected_field_are_also_a_complete_arm() {
    let source = r#"def rename(store, title):
    if title:
        title = store.normalize(title)
        store.show(title)
        if store.writable:
            tree = store.load()
            node = tree.child()
            if "title" in node:
                node["title"] = title
            store.save(tree)
    return store.current()
"#;
    let op = only_operation(source, 3, 10);
    assert_eq!(op.inputs, ["store", "title"]);
    assert_eq!(op.mutates, ["store"]);
    assert!(op.outputs.is_empty());
    assert_eq!((op.children[0].start, op.children[0].end), (6, 10));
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

const BUILD: &str = r#"def group(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = [key] + list(index[key])
            for key in members:
                for peer in members:
                    if key != peer and peer not in index[key]:
                        message = "missing pair"
                        raise ValueError(message)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result
"#;

#[test]
fn stop_at_the_last_check_before_any_caller_updates() {
    let op = only_operation(BUILD, 6, 11);
    assert_eq!(op.inputs, ["index", "key"]);
    assert_eq!(op.outputs, ["members"]);
    assert!(op.mutates.is_empty());
    let inline = BUILD.replace(
        "message = \"missing pair\"\n                        raise ValueError(message)",
        "raise ValueError(key, peer)",
    );
    assert_eq!(only_operation(&inline, 6, 10).hidden, ["peer"]);
    reject(
        BUILD,
        6,
        &[
            (
                "result.append(tuple(members))",
                "result.append((key, members))",
            ),
            (
                "result.append(tuple(members))",
                "result.append((peer, members))",
            ),
            ("for peer in members", "for peer in index"),
            ("key != peer and peer not in index[key]", "key not in index"),
            ("raise ValueError(message)", "return message"),
            (
                "raise ValueError(message)",
                "index.remove(peer)\n                        raise ValueError(message)",
            ),
            ("members = [key]", "audit(); members = [key]"),
        ],
    );
}

const PARSE: &str = r#"def parse(text, convert, accept, reject):
    try:
        number = convert(text)
    except Invalid:
        try:
            number = approximate(text)
        except Invalid:
            if ":" in text:
                split = text.index(":")
                try:
                    radix = convert(text[:split])
                    number = convert(text[split + 1:], radix)
                except BadNumber:
                    return reject(text)
                else:
                    return accept(number)
            else:
                return reject(text)
        else:
            return rounded(number)
    else:
        return accept(number)
"#;

#[test]
fn the_last_conversion_keeps_its_precondition_and_repeated_fallback() {
    let op = only_operation(PARSE, 8, 18);
    assert_eq!(op.inputs, ["text", "accept", "convert", "reject"]);
    assert_eq!(op.hidden, ["radix", "split"]);
    assert!(op.returns_branch && op.outputs.is_empty());
    reject(
        PARSE,
        8,
        &[
            ("return reject(text)", "return reject(number)"),
            ("return reject(text)", "return other(text)"),
            ("return accept(number)", "return accept(radix)"),
            ("return accept(number)", "accept(number)"),
            ("convert(text[:split])", "convert(text)"),
            ("except BadNumber:", "except BadNumber as error:"),
            (
                "if \":\" in text:",
                "if \":\" in text:  # check\n                notify(text)",
            ),
        ],
    );
}

const ATTEMPT: &str = "def export(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)
";

#[test]
fn a_prepared_argument_and_the_call_that_reports_success_stay_together() {
    let op = only_operation(ATTEMPT, 2, 7);
    assert_eq!(op.inputs, ["data", "target"]);
    assert_eq!(op.outputs, ["saved"]);
    assert_eq!(op.hidden, ["folder"]);
    assert!(!op.checks && op.reuse.is_none());
    reject(
        ATTEMPT,
        2,
        &[
            ("data, folder", "data, other"),
            ("data, folder", "saved, folder"),
            ("storage.publish", "target.publish"),
            ("temporary_directory()", "target.pop()"),
            ("temporary_directory()", "temporary_directory(folder)"),
            ("saved = False", "saved = True"),
            ("saved = False", "saved = False\n        log_failure(data)"),
            ("except OSError:", "except OSError as err:"),
            ("except OSError:", "except lookup():"),
            ("except OSError:", "except:"),
            (
                "saved = False",
                "saved = False\n    finally:\n        close()",
            ),
            ("summary(data, saved)", "summary(folder, saved)"),
            ("summary(data, saved)", "saved"),
            ("export(data, target)", "export(data, target, folder)"),
        ],
    );
}

#[test]
fn two_independent_attempts_can_use_the_same_temporary_name() {
    let source = ATTEMPT.replace(
        "    return summary(data, saved)",
        "    with lock():
        finalize(data)
    backup = None
    if requested():
        folder = temporary_directory(prefix='backup')
        backup = True
        try:
            storage.publish(data, folder, destination=target)
        except RuntimeError:
            backup = False
    return summary(saved, backup)",
    );
    let findings = analyze(&source, 1).unwrap();
    let [first, second] = findings[0].plans[0].as_slice() else {
        panic!("{findings:#?}");
    };
    assert_eq!((first.start, first.end), (2, 7));
    assert_eq!((second.start, second.end), (12, 17));
    assert_eq!(first.outputs, ["saved"]);
    assert_eq!(second.outputs, ["backup"]);
    assert!(first.reuse.is_none() && second.reuse.is_none());
    let external = source.replace("finalize(data)", "finalize(folder)");
    for finding in analyze(&external, 3).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(![2, 12].contains(&op.start), "{op:?}");
        }
    }
}
