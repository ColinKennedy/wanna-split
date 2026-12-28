//! Source previews must use exactly the plans reported by the ordinary CLI.
use serde_json::Value;
use std::fs;
use std::path::Path;
use std::process::{Command, Output};
use tempfile::tempdir;

const ALERTS: &str = include_str!("../../experiments/cases/alerts/source.py");
const SHIPPING: &str = include_str!("../../experiments/cases/shipping/source.py");
const CACHE: &str = include_str!("../../experiments/cases/cache-daemon/source.py");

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

fn ranges(file: &str, plan: &[Value], deep: bool, expected: &mut Vec<String>) {
    for op in plan {
        let start = &op["start"];
        let end = &op["end"];
        let code = op["code"].as_str().unwrap();
        expected.push(format!("{file}:{start}: {code} Lines {start}-{end}"));
    }
    if deep {
        for op in plan {
            ranges(file, op["children"].as_array().unwrap(), true, expected);
        }
    }
}

/// Compare locations and plan boundaries in order, including repeated ranges.
fn preview(root: &Path, args: &[&str]) -> String {
    let json = run(root, &[args, &["--json"]].concat());
    let report: Vec<Value> = serde_json::from_str(&json).unwrap();
    let mut expected = Vec::new();
    for entry in report {
        let file = entry["file"].as_str().unwrap();
        for finding in entry["findings"].as_array().unwrap() {
            let function = finding["function"].as_str().unwrap();
            let plans = finding["plans"].as_array().unwrap();
            for (i, plan) in plans.iter().enumerate() {
                expected.push(format!("{function} · Plan {} of {}", i + 1, plans.len()));
                ranges(
                    file,
                    plan.as_array().unwrap(),
                    args.contains(&"deep"),
                    &mut expected,
                );
            }
        }
    }
    let text = run(root, &[args, &["--show-source"]].concat());
    let actual: Vec<_> = text
        .lines()
        .filter_map(|line| {
            if line.contains(" · Plan ") {
                return Some(line.to_owned());
            }
            let (location, message) = line.split_once(": WS")?;
            let (range, _) = message.split_once(':').unwrap();
            Some(format!("{location}: WS{range}"))
        })
        .collect();
    assert_eq!(actual, expected, "{args:?}\n{text}");
    text
}

#[test]
fn plan_limits_apply_per_function_and_each_style_keeps_its_guidance() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    let source = format!("{SHIPPING}\n\n{ALERTS}");
    fs::write(root.join("orders.py"), &source).unwrap();
    fs::write(root.join("rates.py"), SHIPPING).unwrap();
    let ordinary = run(root, &[]);
    assert!(!ordinary.contains("seen = set()"));
    let default = run(root, &["--show-source"]);
    assert_eq!(
        default,
        run(
            root,
            &["--show-source", "--style", "review", "--maximum-plans", "1"]
        )
    );
    for limit in ["1", "3"] {
        for style in ["ranges", "caller", "deep", "review", "outline"] {
            let text = preview(root, &["--maximum-plans", limit, "--style", style]);
            assert!(text.contains(&format!("send_alerts · Plan {limit} of {limit}")));
            assert!(text.contains("orders.py:2: WS201 Lines 2-9: (carrier, order) -> rate"));
            assert!(text.contains("seen = set()"));
            assert!(!text.contains("return len(lines)"));
            assert_eq!(
                text.contains("Keep internal: compact"),
                matches!(style, "caller" | "deep")
            );
            assert_eq!(
                text.contains("Inside the private helper for lines 11-18 only"),
                style == "deep"
            );
            for (kind, guidance) in [
                ("review", "These ranges are evidence of related work"),
                ("outline", "Try outlining each range below"),
                ("deep", "Consider the outer operation first"),
            ] {
                assert_eq!(text.matches(guidance).count(), usize::from(style == kind));
            }
        }
    }
    assert_eq!(fs::read_to_string(root.join("orders.py")).unwrap(), source);
    assert_eq!(fs::read_to_string(root.join("rates.py")).unwrap(), SHIPPING);
}

#[test]
fn one_shared_helper_shows_both_call_sites_in_the_same_plan() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    let source = "def apply(first, second, factor):
    for item in first.values():
        item['cost'] = item['cost'] * factor
    flush(first)
    for item in second.values():
        item['cost'] = item['cost'] * factor
    flush(second)";
    fs::write(root.join("apply.py"), source).unwrap();
    let text = preview(root, &["--maximum-plans", "1"]);
    assert_eq!(text.matches("apply · Plan 1 of 1").count(), 1);
    assert_eq!(text.matches("one shared private helper").count(), 1);
    assert!(text.contains("flush(first)"));
    assert!(text.contains("flush(second)"));
}

#[test]
fn a_suppressed_child_still_appears_as_source_inside_its_parent() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    let line = "for name in os.listdir(self._log_dir):";
    let annotated = CACHE.replace(line, &format!("{line}  # wanna-split: ignore[WS208]"));
    fs::write(root.join("cache.py"), annotated).unwrap();
    let text = preview(root, &["--style", "deep"]);
    assert_eq!(text.matches(line).count(), 1);
    assert!(!text.contains("cache.py:20: WS208"));
    assert!(!text.contains("Inside the private helper for lines 4-28 only"));
    let all = preview(root, &["--style", "deep", "--no-inline-ignores"]);
    assert_eq!(all.matches(line).count(), 2);
    assert!(all.contains("cache.py:20: WS208 Lines 20-26:"));
}

#[test]
fn discovery_and_rule_filters_leave_no_headers_for_empty_files() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    fs::create_dir_all(root.join("src/sub")).unwrap();
    for path in ["src/sub/send.py", "src/quiet.py", "src/other.py"] {
        fs::write(root.join(path), ALERTS).unwrap();
    }
    fs::write(root.join("src/empty.py"), "pass\n").unwrap();
    fs::write(
        root.join("pyproject.toml"),
        "[tool.wanna-split.lint.per-file-ignores]\n'src/quiet.py' = ['WS208']\n",
    )
    .unwrap();
    let text = preview(
        root,
        &[
            "--select",
            "WS208",
            "src/sub/send.py",
            "src/*.py",
            "src/**/*.py",
            "src",
        ],
    );
    assert_eq!(text.matches("limit = config").count(), 2);
    assert!(!text.contains("quiet.py"));
    assert!(!text.contains("empty.py"));
    assert!(!text.contains("seen = set()"));
    assert!(preview(root, &["--select", "WS208", "src/quiet.py"]).is_empty());
    let isolated = preview(root, &["--isolated", "--select", "WS208", "src/quiet.py"]);
    assert!(isolated.contains("quiet.py:23: WS208"));
    assert!(preview(root, &["--ignore", "ALL"]).is_empty());
}

#[test]
fn explicit_and_configured_json_require_an_explicit_text_override() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    fs::write(root.join("alerts.py"), ALERTS).unwrap();
    fs::write(
        root.join("settings.toml"),
        "[tool.wanna-split]\noutput-format = 'json'\nstyle = 'caller'\n",
    )
    .unwrap();
    for opts in [
        &["--json"][..],
        &["--output-format", "json"],
        &["--config", "settings.toml"],
    ] {
        let output = invoke(root, &[opts, &["--show-source"]].concat());
        assert_eq!(output.status.code(), Some(2));
        assert!(output.stdout.is_empty());
        let error = String::from_utf8_lossy(&output.stderr);
        assert!(
            error.contains("--show-source") && error.contains("--output-format text"),
            "{error}"
        );
    }
    let text = run(
        root,
        &[
            "--show-source",
            "--config",
            "settings.toml",
            "--output-format",
            "text",
        ],
    );
    assert!(text.contains("seen = set()"));
    assert!(text.contains("Keep internal:"));
}

#[test]
fn a_project_cannot_opt_users_into_printing_private_source() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    fs::write(root.join("alerts.py"), ALERTS).unwrap();
    fs::write(
        root.join("pyproject.toml"),
        "[tool.wanna-split]\nshow-source = true\n",
    )
    .unwrap();
    let result = invoke(root, &[]);
    assert_eq!(result.status.code(), Some(2));
    assert!(result.stdout.is_empty());
    assert!(String::from_utf8_lossy(&result.stderr).contains("show-source"));
}

#[test]
fn redirected_source_uses_a_fixed_width_regardless_of_columns() {
    let dir = tempdir().unwrap();
    fs::write(dir.path().join("rates.py"), SHIPPING).unwrap();
    let capture = |columns: &str| {
        let output = Command::new(env!("CARGO_BIN_EXE_wanna-split"))
            .current_dir(dir.path())
            .arg("--show-source")
            .env("COLUMNS", columns)
            .output()
            .unwrap();
        assert_eq!(output.status.code(), Some(1));
        String::from_utf8(output.stdout).unwrap()
    };
    let narrow = capture("8");
    assert_eq!(narrow, capture("4096"));
    assert!(narrow
        .lines()
        .any(|line| line.starts_with("rates.py:2:") && line.contains("destination = order")));
}

#[test]
fn previews_keep_their_own_source_and_order_across_worker_batches() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    // More files than can be held in one preview batch, in reverse path order.
    let files: Vec<_> = (0..19).rev().map(|i| format!("item{i:02}.py")).collect();
    for file in &files {
        let source = ALERTS.replace("seen = set()", &format!("seen = set()  # {file}"));
        fs::write(root.join(file), source).unwrap();
    }
    let mut args = vec!["--style", "caller"];
    args.extend(files.iter().map(String::as_str));
    let text = preview(root, &args);
    assert_eq!(text.matches("wanna-split: Consider").count(), 1);
    let comments: Vec<_> = text
        .lines()
        .filter_map(|line| line.split_once("seen = set()  # ").map(|(_, file)| file))
        .collect();
    assert_eq!(comments, files);
}

#[test]
fn informational_commands_skip_analysis_even_with_preview_enabled() {
    let dir = tempdir().unwrap();
    let root = dir.path();
    fs::write(root.join("broken.py"), "def broken(").unwrap();
    for flag in ["--help", "--version", "--rules", "--show-files"] {
        assert_eq!(run(root, &["--show-source", flag]), run(root, &[flag]));
    }
}
