//! A callback may leave its factory only when its captures stay bound.
use read_that_back::splits::planner::analyze;

const ADAPTER: &str = r#"def collect(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results
"#;

#[test]
fn the_adapter_is_selected_before_the_loop_and_styling_is_optional_after_it() {
    let findings = analyze(ADAPTER, 1).unwrap();
    let [choose, finish] = findings[0].plans[0].as_slice() else {
        panic!("{findings:?}");
    };
    assert_eq!((choose.start, choose.end), (4, 8));
    let callback = choose.callback.as_ref().unwrap();
    assert_eq!(callback.name, "wrap");
    assert_eq!(callback.captures, ["emit", "mode"]);
    assert_eq!(choose.inputs, callback.captures);
    assert_eq!(choose.outputs, ["send"]);
    assert_eq!(choose.hidden, ["wrap"]);
    assert_eq!((finish.start, finish.end), (13, 16));
    assert_eq!(finish.inputs, ["results", "self"]);
    assert_eq!(finish.returns.as_deref(), Some("results"));
    assert_eq!(finish.hidden, ["theme"]);
}

#[test]
fn changing_a_captured_binding_can_change_what_the_wrapper_calls() {
    for source in [
        ADAPTER.replace(
            "    def save(item):",
            "    mode = read_mode()\n    def save(item):",
        ),
        ADAPTER.replace(
            "    def save(item):",
            "    emit = record\n    def save(item):",
        ),
        ADAPTER.replace("def wrap(value: Item)", "def wrap(value: Item = get())"),
        ADAPTER.replace(
            "def wrap(value: Item)",
            "@track\n        def wrap(value: Item)",
        ),
        ADAPTER.replace("decorate(value, mode)", "decorate(value, rows)"),
        ADAPTER.replace("if mode in", "if mode.history.pop() in"),
        ADAPTER.replace("send(item)", "wrap(item)"),
        ADAPTER.replace("    def save(item):", "    del mode\n    def save(item):"),
        ADAPTER.replace(
            "    def save(item):",
            "    def save(item):\n        nonlocal mode\n        mode = next_mode()",
        ),
    ] {
        assert!(
            analyze(&source, 3)
                .unwrap()
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .all(|op| op.callback.is_none()),
            "{source}"
        );
    }
}

#[test]
fn a_bare_local_annotation_cannot_become_a_global_lookup_in_the_factory() {
    for binding in ["decorate: Transform", "Item: type", "Result: type"] {
        let source = ADAPTER
            .replace(
                "    results = []",
                &format!("    {binding}\n    results = []"),
            )
            .replace("-> None", "-> Result");
        assert!(
            analyze(&source, 3)
                .unwrap()
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .all(|op| op.callback.is_none()),
            "{source}"
        );
    }
}

#[test]
fn do_not_move_an_unrelated_final_lookup_or_a_simple_return() {
    for source in [
        ADAPTER.replace("in results]", "in rows]"),
        ADAPTER.replace("self.load(self.label)", "load(rows)"),
        ADAPTER.replace("self.load(self.label)", "self.pop(self.label)"),
        ADAPTER.replace("if self.label:", "if self.labels.pop():"),
        ADAPTER.replace(
            "decorate(value, theme)",
            "decorate(value, theme, self.labels.pop())",
        ),
        ADAPTER.replace("decorate(value, theme)", "decorate(value, mode)"),
        ADAPTER.replace("return results", "return rows"),
        ADAPTER.replace("in results]", "in results if valid(value)]"),
    ] {
        assert!(
            analyze(&source, 3)
                .unwrap()
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .all(|op| op.start != 13),
            "{source}"
        );
    }
}
