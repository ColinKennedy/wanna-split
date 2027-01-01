//! Suggestions that need one line to move first, with `--allow-reordering`.
mod program;
mod scenarios;

use scenarios::{Scenario, BETTER, COPY_MOVES_UP};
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
        text.contains("WS201 Lines 10-21 except 12: (host, settings) -> connection\n"),
        "{text}"
    );
    assert!(text.contains(
        "First move line 12 above line 10. Proven safe: it only stores `host` in `original_host`, and nothing it passes changes those.\n"
    ), "{text}");

    let json: serde_json::Value =
        serde_json::from_str(&report(&["--allow-reordering", "--json"], "")).unwrap();
    assert_eq!(
        json[0]["findings"][0]["plans"][0][0]["reorder"],
        serde_json::json!({
            "start": 12,
            "end": 12,
            "to": "before",
            "passes": {"start": 10, "end": 11},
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
