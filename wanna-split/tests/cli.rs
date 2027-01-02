//! Exercise discovery, configuration and suppression through the installed command's interface.
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use tempfile::tempdir;

const ALERTS: &str = include_str!("../../experiments/cases/alerts/source.py");

fn write(root: &Path, name: &str, source: &str) {
    let file = root.join(name);
    fs::create_dir_all(file.parent().unwrap()).unwrap();
    fs::write(file, source).unwrap();
}

fn invoke(root: &Path, args: &[&str]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_wanna-split"))
        .current_dir(root)
        .args(args)
        .output()
        .unwrap()
}

fn run(root: &Path, args: &[&str]) -> String {
    let output = invoke(root, args);
    assert!(
        matches!(output.status.code(), Some(0 | 1)),
        "{args:?}: {}",
        String::from_utf8_lossy(&output.stderr)
    );
    String::from_utf8(output.stdout).unwrap()
}

fn json(root: &Path, args: &[&str]) -> Value {
    let output = invoke(root, args);
    let report: Vec<Value> = serde_json::from_slice(&output.stdout).unwrap_or_else(|err| {
        panic!(
            "{args:?}: {err}: {}",
            String::from_utf8_lossy(&output.stderr)
        )
    });
    let found = report
        .iter()
        .any(|file| !file["findings"].as_array().unwrap().is_empty());
    assert_eq!(output.status.code(), Some(i32::from(found)), "{args:?}");
    Value::Array(report)
}

#[test]
fn ci_fails_only_for_visible_findings_and_errors_take_precedence() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    write(root, "alerts.py", ALERTS);
    write(root, "clean.py", "def ok():\n    return True\n");
    write(root, "broken.py", "def broken(");
    write(
        root,
        "ignored.py",
        &ALERTS.replacen("send):", "send):  # wanna-split: ignore", 1),
    );
    for flags in [
        &[][..],
        &["--json"],
        &["--style", "deep", "--maximum-plans", "3"],
        &["--style", "ranges", "--show-source"],
    ] {
        for (paths, expected) in [
            (&["clean.py", "ignored.py"][..], 0),
            (&["alerts.py", "--ignore", "ALL"], 0),
            (&["ignored.py", "--no-inline-ignores"], 1),
            (&["alerts.py", "clean.py"], 1),
            (&["clean.py", "alerts.py"], 1),
            (&["alerts.py", "broken.py"], 2),
        ] {
            let args = [flags, paths].concat();
            let output = invoke(root, &args);
            assert_eq!(output.status.code(), Some(expected), "{args:?}");
            if expected == 2 {
                assert!(String::from_utf8_lossy(&output.stderr).contains("broken.py"));
                if flags.contains(&"--json") {
                    assert!(output.stdout.is_empty());
                }
            } else {
                assert!(output.stderr.is_empty());
                assert_eq!(
                    !output.stdout.is_empty(),
                    expected == 1 || flags.contains(&"--json")
                );
            }
        }
    }
    for flag in ["--rules", "--show-files", "--version", "--help"] {
        let output = invoke(root, &[flag]);
        assert!(output.status.success(), "{flag}");
        assert!(!output.stdout.is_empty());
    }
}

fn paths(report: &Value) -> Vec<PathBuf> {
    report
        .as_array()
        .unwrap()
        .iter()
        .map(|entry| PathBuf::from(entry["file"].as_str().unwrap()))
        .collect()
}

fn starts(report: &Value, file: usize) -> Vec<u64> {
    report[file]["findings"][0]["plans"][0]
        .as_array()
        .unwrap()
        .iter()
        .map(|op| op["start"].as_u64().unwrap())
        .collect()
}

#[test]
fn the_readme_ranges_have_the_same_rule_ids_in_text_json_and_the_inventory() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    write(root, "alerts.py", ALERTS);
    let text = run(root, &["--style", "caller", "alerts.py"]);
    let report = json(root, &["--json", "alerts.py"]);
    let rules = run(root, &["--rules"]);
    let plan = &report[0]["findings"][0]["plans"][0];
    for (i, (code, start, end)) in [("WS201", 2, 7), ("WS201", 9, 19), ("WS208", 23, 26)]
        .into_iter()
        .enumerate()
    {
        assert!(text.contains(&format!("{code} Lines {start}-{end}:")));
        assert!(rules.lines().any(|line| line.starts_with(code)));
        assert_eq!(plan[i]["code"], code);
        assert_eq!(plan[i]["start"], start);
        assert_eq!(plan[i]["end"], end);
    }
    assert_eq!(plan[0]["children"][0]["code"], "WS201");
    assert_eq!(fs::read_to_string(root.join("alerts.py")).unwrap(), ALERTS);
}

#[test]
fn globs_dirs_and_explicit_files_coexist_without_duplicates_or_reordering() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    for file in [
        "src/a.py",
        "src/sub/b.py",
        "src/sub/c.pyi",
        "src/z.py",
        "script",
        "readme.md",
    ] {
        write(root, file, "pass");
    }
    let report = json(
        root,
        &[
            "--json",
            "script",
            "src/z.py",
            "src/*.py",
            "src/**/*.py",
            "src",
        ],
    );
    assert_eq!(
        paths(&report),
        [
            "script",
            "src/z.py",
            "src/a.py",
            "src/sub/b.py",
            "src/sub/c.pyi"
        ]
        .map(PathBuf::from)
    );
    let shallow = json(root, &["--json", "src/*.py"]);
    assert_eq!(paths(&shallow), ["src/a.py", "src/z.py"].map(PathBuf::from));
    let recursive = json(root, &["--json", "src/**/*.py"]);
    assert_eq!(
        paths(&recursive),
        ["src/a.py", "src/sub/b.py", "src/z.py"].map(PathBuf::from)
    );
    assert_eq!(run(root, &["--show-files"]).lines().count(), 4);
    assert!(run(root, &[]).is_empty());
}

#[test]
fn each_file_keeps_its_project_settings_and_its_argument_position() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    write(root, "last/alerts.py", ALERTS);
    write(root, "first/alerts.py", ALERTS);
    write(root, "empty.py", "pass");
    write(
        root,
        "first/pyproject.toml",
        "[tool.wanna-split]\nselect = ['WS208']",
    );
    write(
        root,
        "last/pyproject.toml",
        "[tool.wanna-split]\nignore = ['WS208']",
    );
    let args = ["last/alerts.py", "empty.py", "first/alerts.py"];
    let [last, empty, first] = args.map(|name| run(root, &[name]));
    // Each report alone begins with its path and the advice. Together they
    // share the advice of the first one.
    let (_, findings) = first.split_once("send_alerts\n").unwrap();
    assert_eq!(empty, "");
    assert_eq!(
        run(root, &args),
        format!("{last}first/alerts.py\nsend_alerts\n{findings}")
    );
    let report = json(root, &["--json", args[0], args[1], args[2]]);
    assert_eq!(paths(&report), args.map(PathBuf::from));
    assert_eq!(starts(&report, 0), [2, 9]);
    assert_eq!(report[1]["findings"], serde_json::json!([]));
    assert_eq!(starts(&report, 2), [23]);
}

#[test]
fn an_error_keeps_earlier_text_and_reports_the_first_bad_argument() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    write(root, "good.py", ALERTS);
    write(root, "z.py", "def broken(");
    write(root, "a.py", "def oops(");
    write(root, "after.py", ALERTS);
    let valid = run(root, &["good.py"]);
    for (first, second) in [("z.py", "a.py"), ("a.py", "z.py")] {
        let args = ["good.py", first, second, "after.py"];
        let text = invoke(root, &args);
        assert_eq!(text.status.code(), Some(2));
        assert_eq!(text.stdout, valid.as_bytes());
        let error = String::from_utf8_lossy(&text.stderr);
        assert!(error.contains(first) && !error.contains(second), "{error}");
        let json = invoke(root, &["--json", args[0], first, second, args[3]]);
        assert_eq!(json.status.code(), Some(2));
        assert!(json.stdout.is_empty());
        assert_eq!(json.stderr, text.stderr);
    }
}

#[test]
fn project_and_per_file_settings_apply_relative_to_their_own_directory() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    write(
        root,
        "pyproject.toml",
        r#"
        [tool.ruff]
        line-length = 88
        [tool.wanna-split]
        include = ["pkg/**/*.py"]
        extend-include = ["*.pyx"]
        extend-exclude = ["generated"]
        output-format = "json"
        [tool.wanna-split.lint]
        ignore = ["WS208"]
        [tool.wanna-split.lint.per-file-ignores]
        "pkg/test_*.py" = ["WS201"]
    "#,
    );
    for name in [
        "pkg/app.py",
        "pkg/sub/test_deep.py",
        "pkg/test_app.py",
        "pkg/generated/app.py",
        "pkg/tools.pyx",
        "other.py",
    ] {
        write(root, name, ALERTS);
    }
    // Settings in a skipped directory must never be read.
    write(root, "pkg/generated/pyproject.toml", "not valid TOML");
    let report = json(&root.join("pkg"), &[]);
    assert_eq!(
        paths(&report),
        ["app.py", "sub/test_deep.py", "test_app.py", "tools.pyx"].map(PathBuf::from)
    );
    for i in [0, 1, 3] {
        assert_eq!(starts(&report, i), [2, 9]);
    }
    assert_eq!(report[2]["findings"], serde_json::json!([]));
    let report = json(root, &["--isolated", "--json", "pkg/test_app.py"]);
    assert_eq!(starts(&report, 0), [2, 9, 23]);
}

#[test]
fn explicit_files_bypass_excludes_unless_forced() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    write(
        root,
        "pyproject.toml",
        "[tool.wanna-split]\nextend-exclude=['generated']",
    );
    write(root, "generated/test.py", ALERTS);
    assert!(run(root, &["--show-files", "."]).is_empty());
    assert!(run(root, &["--show-files", "generated/test.py"]).contains("test.py"));
    assert_eq!(
        json(root, &["--json", "--force-exclude", "generated/test.py"]),
        serde_json::json!([])
    );
}

#[test]
fn cli_overrides_and_specificity_are_consistent_across_alternative_plans() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    write(root, "alerts.py", ALERTS);
    write(
        root,
        "settings.toml",
        r#"
        [tool.wanna-split]
        maximum-plans = 3
        output-format = "json"
        select = ["WS2"]
        ignore = ["WS20"]
        extend-select = ["WS201"]
    "#,
    );
    let report = json(root, &["--config", "settings.toml"]);
    let plans = &report[0]["findings"][0]["plans"];
    assert_eq!(plans.as_array().unwrap().len(), 2);
    assert_eq!(starts(&report, 0), [2, 9]);
    assert_eq!(plans[1][0]["end"], 5);
    let report = json(
        root,
        &[
            "--config",
            "settings.toml",
            "--maximum-plans",
            "1",
            "--ignore",
            "WS201",
        ],
    );
    assert_eq!(starts(&report, 0), [23]);
    let text = run(
        root,
        &[
            "--config",
            "settings.toml",
            "--output-format",
            "text",
            "--extend-ignore",
            "WS201",
        ],
    );
    assert!(text.is_empty());
    let report = json(
        root,
        &["--json", "--maximum-plans", "3", "--select", "WS208"],
    );
    assert_eq!(starts(&report, 0), [23]);
    assert_eq!(
        report[0]["findings"][0]["plans"].as_array().unwrap().len(),
        1
    );
}

#[test]
fn a_block_comment_only_suppresses_its_own_range_even_with_the_same_rule_elsewhere() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    for (replacement, expected) in [
        (
            "    seen = set()  # wanna-split: ignore[WS201,WS204]",
            vec![2, 23],
        ),
        (
            "    # wanna-split: ignore[WS201]\n    seen = set()",
            vec![2, 24],
        ),
        (
            "    seen = set()  # wanna-split: ignore[WS208]",
            vec![2, 9, 23],
        ),
    ] {
        let source = ALERTS.replace("    seen = set()", replacement);
        write(root, "alerts.py", &source);
        let report = json(root, &["--json", "alerts.py"]);
        assert_eq!(starts(&report, 0), expected);
        assert_eq!(fs::read_to_string(root.join("alerts.py")).unwrap(), source);
    }
}

#[test]
fn a_definition_ignore_covers_all_plans_in_just_that_function() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    let annotated = ALERTS.replacen("send):", "send):  # wanna-split: ignore[WS201, WS208]", 1);
    let other = ALERTS.replace("send_alerts", "send_other");
    write(root, "alerts.py", &format!("{annotated}\n{other}"));
    let report = json(root, &["--json", "--maximum-plans", "3"]);
    let findings = report[0]["findings"].as_array().unwrap();
    assert_eq!(findings.len(), 1);
    assert_eq!(findings[0]["function"], "send_other");
    let visible = json(root, &["--json", "--no-inline-ignores"]);
    assert_eq!(visible[0]["findings"].as_array().unwrap().len(), 2);
}

#[test]
fn invalid_selectors_and_malformed_directives_are_actionable_errors() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    let output = invoke(root, &["--ignore", "WS299"]);
    assert_eq!(output.status.code(), Some(2));
    assert!(String::from_utf8_lossy(&output.stderr).contains("WS299"));
    for directive in [
        "ignore[WS299]",
        "ignore[]",
        "ignore[WS201,]",
        "ignore[WS201",
    ] {
        write(
            root,
            "bad.py",
            &format!("def f():\n    pass  # wanna-split: {directive}\n"),
        );
        let output = invoke(root, &["--json"]);
        assert!(output.stdout.is_empty());
        assert_eq!(output.status.code(), Some(2));
        let error = String::from_utf8_lossy(&output.stderr);
        assert!(
            error.contains("bad.py: line 2") && error.contains("ignore"),
            "{error}"
        );
    }
}

#[test]
fn advice_is_printed_once_however_many_files_have_findings() {
    let dir = tempdir().unwrap();
    for name in ["a.py", "b.py", "c.py"] {
        write(dir.path(), name, ALERTS);
    }
    for (style, advice) in [
        ("ranges", "Consider these private helpers"),
        ("review", "These ranges are evidence of related work"),
        ("outline", "Try outlining each range below"),
    ] {
        let text = run(dir.path(), &["--style", style]);
        assert_eq!(text.matches(advice).count(), 1, "{style}");
        assert_eq!(text.matches("Plan 1").count(), 3, "{style}");
    }
}
