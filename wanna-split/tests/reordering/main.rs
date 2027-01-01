//! Suggestions that need one line to move first, with `--allow-reordering`.
mod program;
mod scenarios;

use scenarios::{Scenario, BETTER, COPY_MOVES_UP, NO_GAIN};
use wanna_split::splits::planner::{
    analyze_with_reordering, analyze_with_rules, Finding, Operation, Reorder, Safety, Side,
};

fn analyze(source: &str) -> Vec<Finding> {
    analyze_with_rules(source, 1, |_| true, true).unwrap()
}

fn analyze_allowed(source: &str) -> Vec<Finding> {
    analyze_with_reordering(source, 1, |_| true, true).unwrap()
}

fn best_plan(findings: Vec<Finding>) -> Vec<Operation> {
    findings
        .into_iter()
        .next()
        .map(|mut finding| finding.plans.remove(0))
        .unwrap_or_default()
}

fn find_moves(source: &str) -> Vec<Reorder> {
    best_plan(analyze_allowed(source))
        .into_iter()
        .filter_map(|op| op.reorder)
        .collect()
}

/// Count by running Python on the result, without any help from the planner.
#[test]
fn a_proven_move_leaves_fewer_names_and_changes_nothing_else() {
    for scenario in BETTER {
        let Scenario {
            name,
            function,
            source,
            calls,
            left,
            gone,
        } = scenario;
        let ordinary = best_plan(analyze(source));
        let plan = best_plan(analyze_allowed(source));
        let moves: Vec<_> = plan.iter().filter_map(|op| op.reorder.as_ref()).collect();
        assert_eq!(moves.len(), 1, "{name}");
        assert_eq!(moves[0].safety, Safety::Proven, "{name}");

        let outcomes = program::run(
            function,
            calls,
            &[
                source,
                &program::split(source, &ordinary),
                &program::reorder(source, &plan),
                &program::split(source, &plan),
            ],
        );
        let [original, without, moved, with] = &outcomes[..] else {
            panic!("{name}: {outcomes:?}");
        };
        assert!(
            original.seen.iter().any(|line| line.starts_with("raised")),
            "{name}"
        );
        assert_eq!(original.seen, moved.seen, "{name}");
        assert_eq!(original.seen, with.seen, "{name}");
        assert_eq!(with.names, *left, "{name}");
        let mut names = [*left, *gone].concat();
        names.sort_unstable();
        assert_eq!(without.names, names, "{name}");
        assert!(!gone.is_empty(), "{name}");
    }
}

#[test]
fn both_directions_have_proven_scenarios() {
    let count = |side| {
        let moves = BETTER.iter().flat_map(|one| find_moves(one.source));
        moves.filter(|reorder| reorder.to == side).count()
    };
    assert!(count(Side::Before) >= 2);
    assert!(count(Side::After) >= 2);
}

#[test]
fn a_safe_move_without_a_gain_changes_nothing() {
    for (name, source) in NO_GAIN {
        let plans = |findings: Vec<Finding>| findings.into_iter().map(|finding| finding.plans);
        assert!(
            plans(analyze(source)).eq(plans(analyze_allowed(source))),
            "{name}"
        );
    }
}

/// Put `line` where [`COPY_MOVES_UP`] copies a name. Nothing is suggested for
/// that function without a move, so every move here comes from the line.
fn with_line(line: &str) -> String {
    let old = "    original_host = host\n";
    assert!(COPY_MOVES_UP.source.contains(old));
    COPY_MOVES_UP.source.replace(old, line)
}

#[test]
fn a_move_that_could_matter_needs_review_and_says_why() {
    for (value, reason) in [
        (
            "message.host",
            "reading `message.host` can run code or fail",
        ),
        (
            "find_name(host)",
            "calling `find_name(host)` can have effects or fail",
        ),
        ("host[0]", "looking up `host[0]` can run code or fail"),
        (
            "host + message",
            "evaluating `host + message` can run code or fail",
        ),
        (
            "HOST",
            "other code can change `HOST`, which is not a local variable",
        ),
    ] {
        let moves = find_moves(&with_line(&format!("    original_host = {value}\n")));
        let [reorder] = &moves[..] else {
            panic!("{value}: {moves:?}");
        };
        assert_eq!(reorder.safety, Safety::Review, "{value}");
        assert_eq!(reorder.reason, reason);
    }
}

#[test]
fn a_shared_variable_needs_review() {
    let source = with_line("    original_host = host\n").replace(
        "    options = {\"client\": \"publisher\"}\n",
        "    show = lambda: log(original_host)\n    options = {\"client\": \"publisher\"}\n",
    );
    let source = source.replace("    connection.close()", "    connection.close(show)");
    let moves = find_moves(&source);
    let [reorder] = &moves[..] else {
        panic!("{moves:?}");
    };
    assert_eq!(reorder.safety, Safety::Review);
    assert_eq!(
        reorder.reason,
        "a nested function can read `original_host` at any time"
    );
}

#[test]
fn a_variable_keeps_a_line_in_its_place() {
    for line in [
        // The lines above make `user`, and the lines below use the new one.
        "    original_host, user = host, user.strip()\n",
        "    options[\"host\"] = original_host = host\n",
        "    original_host, settings = host, settings.copy()\n",
        // The lines above make `user`, and the lines below replace `host`.
        "    original_host = (user, host)\n",
    ] {
        assert_eq!(find_moves(&with_line(line)), [], "{line}");
    }
}

#[test]
fn a_copy_never_passes_a_new_value_of_the_original() {
    let source = with_line("    host = host.strip()\n    original_host = host\n");
    let moves = find_moves(&source);
    assert!(
        moves.iter().all(|reorder| reorder.to == Side::After),
        "{moves:?}"
    );
}

#[test]
fn control_flow_keeps_a_line_in_its_place() {
    // Any work would be done too early, or not at all.
    let source =
        with_line("    assert user, host\n    original_host = find_name(host)\n    assert host\n");
    assert_eq!(find_moves(&source), []);
    for line in [
        "    original_host = yield host\n",
        "    original_host = await find_name(host)\n",
    ] {
        let source = with_line(line).replace("def publish", "async def publish");
        assert_eq!(find_moves(&source), [], "{line}");
    }
}

#[test]
fn an_exception_handler_keeps_a_line_in_its_place() {
    let source = r#"
def publish(host, message, settings):
    try:
        options = {"client": "publisher"}
        user = settings.get("user")
        stage = "options"
        if user:
            password = settings["password"]
            options["login"] = (user, password)
        timeout = settings.get("timeout", 30)
        options["timeout"] = timeout
        name, port = split_host(host)
        options["address"] = (name, port)
        connection = connect(options)
        stage = "message"
        connection.send(message)
        connection.close()
    except KeyError as error:
        report(ON_ERROR, error)
        return False
    report(stage, None)
    return True
"#;
    // Only the second handler can tell how far the block got.
    let moves = find_moves(&source.replace("ON_ERROR", "host"));
    assert_eq!(moves.len(), 1);
    assert_eq!(moves[0].lines.start, 6);
    assert_eq!(moves[0].safety, Safety::Proven);
    let source = source.replace("ON_ERROR", "stage");
    assert!(find_moves(&source).iter().all(|one| one.lines.start != 6));
}

#[test]
fn a_replaced_object_needs_review_because_its_cleanup_would_move() {
    let source = r#"
def watch(names, pool):
    for name in names:
        options = {"client": "watcher"}
        user = pool.find_user(name)
        holder = None
        if user:
            password = pool.find_password(user)
            options["login"] = (user, password)
        timeout = pool.find_timeout(name)
        options["timeout"] = timeout
        host, port = pool.find_address(name)
        options["address"] = (host, port)
        connection = pool.connect(options)
        if not connection.is_ready(name):
            pool.report(name, holder, None)
            continue
        holder = pool.hold(connection)
        pool.report(name, holder, connection)
"#;
    let plan = best_plan(analyze_allowed(source));
    let moves = find_moves(source);
    let [reorder] = &moves[..] else {
        panic!("{moves:?}");
    };
    assert_eq!(reorder.safety, Safety::Review);
    assert_eq!(
        reorder.reason,
        "`holder` may already hold an object, and replacing it can run its cleanup code"
    );

    // Python agrees: the cleanup of the first object moves with the line.
    let calls = r#"
class Held:
    def __del__(self):
        log("clean up")

class Pool:
    def __getattr__(self, name):
        if name == "hold":
            return lambda connection: Held()
        if name == "find_address":
            return lambda name: ("host", 1)
        return lambda *values: log(name) or (self if name == "connect" else "x")

    def is_ready(self, name):
        return name != "c"

CALLS = [lambda: watch(["a", "b", "c"], Pool()), lambda: watch(3, Pool())]
"#;
    let moved = program::reorder(source, &plan);
    let outcomes = program::run("watch", calls, &[source, &moved]);
    assert_ne!(outcomes[0].seen, outcomes[1].seen);
}

#[test]
fn a_call_for_its_effect_keeps_its_place() {
    // Work never passes the call, because that could show. It goes down instead.
    let source = with_line("    log.debug(user)\n    original_host = find_name(host)\n");
    let moves = find_moves(&source);
    assert_eq!(moves.len(), 1);
    assert_eq!((moves[0].lines.start, moves[0].to), (6, Side::After));
    // A plain copy cannot make a difference to the call.
    let source = with_line("    log.debug(user)\n    original_host = host\n");
    let moves = find_moves(&source);
    assert_eq!(moves.len(), 1);
    assert_eq!((moves[0].lines.start, moves[0].to), (6, Side::Before));
    assert_eq!(moves[0].safety, Safety::Proven);
}

#[test]
fn a_name_without_a_certain_value_needs_review() {
    let source = with_line("    original_host = alias\n").replace(
        "    options = {\"client\": \"publisher\"}\n",
        "    if host:\n        alias = host\n    options = {\"client\": \"publisher\"}\n",
    );
    let moves = find_moves(&source);
    let [reorder] = &moves[..] else {
        panic!("{moves:?}");
    };
    assert_eq!(reorder.safety, Safety::Review);
    assert_eq!(reorder.reason, "`alias` may not have a value there");
}

#[test]
fn a_block_that_looks_at_its_variables_stays_whole() {
    let source = with_line("    original_host = host\n").replace(
        "    timeout = settings.get(\"timeout\", 30)\n",
        "    timeout = locals()\n",
    );
    assert_eq!(find_moves(&source), []);
}

#[test]
fn a_deleted_name_keeps_its_place() {
    let source = with_line("    original_host = host\n    del user\n");
    let source = source.replace("    if user:\n", "    if settings:\n        user = host\n");
    let moves = find_moves(&source);
    assert!(
        moves.iter().all(|reorder| reorder.lines.start != 6),
        "{moves:?}"
    );
}

fn report(args: &[&str], settings: &str) -> String {
    let root = tempfile::tempdir().unwrap();
    std::fs::write(root.path().join("publish.py"), COPY_MOVES_UP.source).unwrap();
    std::fs::write(
        root.path().join("pyproject.toml"),
        format!("[tool.wanna-split]\n{settings}"),
    )
    .unwrap();
    let output = std::process::Command::new(env!("CARGO_BIN_EXE_wanna-split"))
        .current_dir(root.path())
        .args(args)
        .arg("publish.py")
        .output()
        .unwrap();
    assert!(output.stderr.is_empty(), "{output:?}");
    String::from_utf8(output.stdout).unwrap()
}

#[test]
fn text_and_json_name_the_line_the_place_and_the_certainty() {
    let text = report(&["--allow-reordering"], "");
    assert!(
        text.contains("WS201 Lines 3-14 except 5: (host, settings) -> connection\n"),
        "{text}"
    );
    assert!(text.contains(
        "First move line 5 above line 3. Proven safe: it only stores `host` in `original_host`, and nothing it passes changes those.\n"
    ), "{text}");

    let json: serde_json::Value =
        serde_json::from_str(&report(&["--allow-reordering", "--json"], "")).unwrap();
    assert_eq!(
        json[0]["findings"][0]["plans"][0][0]["reorder"],
        serde_json::json!({
            "start": 5,
            "end": 5,
            "to": "before",
            "passes": {"start": 3, "end": 4},
            "safety": "proven safe",
            "reason": "it only stores `host` in `original_host`, and nothing it passes changes those",
        })
    );
}

#[test]
fn a_source_preview_leaves_out_the_moved_line() {
    let text = report(&["--allow-reordering", "--show-source"], "");
    assert!(text.contains("user = settings.get"), "{text}");
    assert!(!text.contains("original_host = host"), "{text}");
}

#[test]
fn nothing_moves_unless_the_flag_or_the_project_allows_it() {
    assert_eq!(report(&[], ""), "");
    assert!(!report(&["--json"], "").contains("reorder"));
    assert_eq!(report(&[], "allow-reordering = false\n"), "");
    let allowed = report(&["--allow-reordering"], "");
    assert_eq!(report(&[], "allow-reordering = true\n"), allowed);
    assert_eq!(
        report(&["--allow-reordering"], "allow-reordering = false\n"),
        allowed
    );
}
