//! Recover the helpers of readable functions after their bodies were inlined.
//!
//! Each folder in `experiments/cases` with an `expected.json` takes part. The
//! ranges in that file come from `experiments/inline.py`, which never runs
//! this program. A boundary that is not found yet has a `gap.json` that says
//! what is suggested instead and why. Both an improvement and a new mistake
//! make such a case fail, so a gap can neither grow nor go stale unnoticed.
use read_that_back::splits::planner::analyze;
use serde_json::Value;
use std::{
    fmt::Write,
    fs,
    path::{Path, PathBuf},
};

type Ranges = Vec<(usize, usize)>;

fn cases() -> Vec<PathBuf> {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../experiments/cases");
    let mut cases: Vec<_> = fs::read_dir(root)
        .unwrap()
        .map(|entry| entry.unwrap().path())
        .filter(|path| path.join("expected.json").exists())
        .collect();
    cases.sort();
    cases
}

fn json(path: &Path) -> Value {
    serde_json::from_str(&fs::read_to_string(path).unwrap()).unwrap()
}

fn range(value: &Value) -> (usize, usize) {
    let line = |index: usize| value[index].as_u64().unwrap() as usize;
    (line(0), line(1))
}

/// Read what is suggested for one file of a case, if that is a known gap.
fn gap(case: &Path, file: &str) -> Option<Ranges> {
    let path = case.join("gap.json");
    let gaps = path.exists().then(|| json(&path))?;
    let gap = gaps.get(file)?;
    assert!(
        gap["reason"].as_str().is_some_and(|text| !text.is_empty()),
        "{} needs a reason",
        path.display()
    );
    Some(gap["found"].as_array().unwrap().iter().map(range).collect())
}

/// List the suggestions for one function. Silence is an empty list. A method
/// is reported along with its class, as in `Registry.find`.
fn suggested(source: &str, function: &str) -> Ranges {
    analyze(source, 1)
        .unwrap()
        .iter()
        .filter(|finding| finding.function.rsplit('.').next() == Some(function))
        .flat_map(|finding| &finding.plans[0])
        .map(|operation| (operation.start, operation.end))
        .collect()
}

/// Find the entry point, which is the first function in both files.
fn entry(source: &str) -> &str {
    let header = source
        .lines()
        .find_map(|line| line.trim_start().strip_prefix("def "))
        .unwrap();
    header.split('(').next().unwrap()
}

/// List the lines of the helpers that were inlined.
fn boundaries(case: &Path) -> Ranges {
    let expected = json(&case.join("expected.json"));
    let mut ranges: Ranges = expected.as_object().unwrap().values().map(range).collect();
    // A map keeps no order. The lines of the helpers do.
    ranges.sort_unstable();
    ranges
}

/// Compare every case before failing, so one run shows the whole picture.
fn compare(file: &str, wanted: impl Fn(&Path) -> Ranges) {
    let cases = cases();
    assert!(!cases.is_empty());
    let mut problems = String::new();
    for case in &cases {
        let source = fs::read_to_string(case.join(file).with_extension("py")).unwrap();
        let found = suggested(&source, entry(&source));
        let wanted = wanted(case);
        let name = case.file_name().unwrap().to_string_lossy();
        match gap(case, file) {
            Some(_) if found == wanted => {
                writeln!(problems, "{name}: solved. Remove {file:?} from gap.json").unwrap();
            }
            Some(known) if found != known => {
                writeln!(
                    problems,
                    "{name}: wanted {wanted:?}, knew of {known:?}, found {found:?}"
                )
                .unwrap();
            }
            None if found != wanted => {
                writeln!(problems, "{name}: wanted {wanted:?}, found {found:?}").unwrap();
            }
            _ => {}
        }
    }
    assert!(problems.is_empty(), "\n{problems}");
}

#[test]
fn recovers_the_original_boundaries() {
    compare("source", boundaries);
}

/// Some boundaries leave no room for taste. `clear.json` names them all, and
/// lists under `missed` those that are not found yet. A boundary can only leave
/// that list. Losing one that was found always fails, whatever `gap.json` says.
#[test]
fn keeps_every_clear_boundary() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../experiments/cases");
    let list = json(&root.join("clear.json"));
    let mut problems = String::new();
    for (name, helpers) in list["clear"].as_object().unwrap() {
        let case = root.join(name);
        let source = fs::read_to_string(case.join("source.py")).unwrap();
        let expected = json(&case.join("expected.json"));
        let found = suggested(&source, entry(&source));
        for helper in helpers.as_array().unwrap() {
            let wanted = range(&expected[helper.as_str().unwrap()]);
            let is_known = list["missed"][name]
                .as_array()
                .is_some_and(|missed| missed.contains(helper));
            match (found.contains(&wanted), is_known) {
                (true, true) => {
                    writeln!(problems, "{name}: found {helper}. Remove it from `missed`").unwrap();
                }
                (false, false) => {
                    writeln!(
                        problems,
                        "{name}: lost {helper} {wanted:?}, found {found:?}"
                    )
                    .unwrap();
                }
                _ => {}
            }
        }
    }
    assert!(problems.is_empty(), "\n{problems}");
}

#[test]
fn leaves_the_readable_caller_alone() {
    compare("reference", |_| Ranges::new());
}

/// Writing `gap.json` and `clear.json` again accepts whatever is suggested by
/// then. These limits do not follow, so a loss cannot hide in such a refresh.
/// Tighten them after an improvement. Loosening one accepts a loss, so say why
/// in the commit.
#[test]
fn recovery_never_gets_worse() {
    let (mut found, mut wrong, mut disturbed) = (0, 0, 0);
    for case in cases() {
        let read = |file| fs::read_to_string(case.join(file)).unwrap();
        let source = read("source.py");
        let wanted = boundaries(&case);
        let ranges = suggested(&source, entry(&source));
        let right = ranges.iter().filter(|range| wanted.contains(range)).count();
        found += right;
        wrong += ranges.len() - right;
        let reference = read("reference.py");
        disturbed += usize::from(!suggested(&reference, entry(&reference)).is_empty());
    }
    assert!(found >= 47, "found {found} boundaries");
    assert!(wrong <= 14, "suggested {wrong} other ranges");
    assert!(disturbed <= 9, "disturbed {disturbed} readable callers");

    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../experiments/cases");
    let list = json(&root.join("clear.json"));
    let count = |part: &str| -> usize {
        let cases = list[part].as_object().unwrap().values();
        cases.map(|helpers| helpers.as_array().unwrap().len()).sum()
    };
    assert!(count("clear") >= 48, "{} are clear", count("clear"));
    assert!(count("missed") <= 7, "{} are missed", count("missed"));
}

#[test]
fn every_missed_boundary_is_a_clear_one() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../experiments/cases");
    let list = json(&root.join("clear.json"));
    for (name, helpers) in list["missed"].as_object().unwrap() {
        let clear = list["clear"][name].as_array();
        for helper in helpers.as_array().unwrap() {
            assert!(
                clear.is_some_and(|clear| clear.contains(helper)),
                "{name}: {helper} is missed but not listed as clear"
            );
        }
    }
}

#[test]
fn reads_the_suggestions_for_a_method() {
    // A filter that misses methods would pass every caller that has a class.
    let source = "class Reader:
    def load(self, package):
        path = package.manifest
        document = parse(path.read_text())
        title = document['title']
        return format_heading(title)
";
    assert_eq!(entry(source), "load");
    assert_eq!(suggested(source, entry(source)), [(3, 5)]);
}
