//! Copies of one operation, and neighbors that hand over a single value.

mod common;

use common::analyze_longer;
fn ranges(source: &str) -> Vec<(usize, usize)> {
    let findings = analyze_longer(source, 1);
    findings.first().map_or(vec![], |finding| {
        let plan = finding.plans[0].iter();
        plan.map(|op| (op.start, op.end)).collect()
    })
}

/// Collect names from an attribute of `options`, under the given local names.
fn collect(result: &str, attribute: &str, item: &str) -> String {
    format!(
        "    entries = clean(options.{attribute})
    output = defaultdict(set)
    for {item} in entries:
        parts = divide({item})
        family = parts[0]
        names = parts[1:]
        if not names:
            raise ValueError('{attribute} needs a name')
        family = parse(family)
        output[family].update(names)
    {result} = list(output.items())
"
    )
}

fn twice(second: &str) -> String {
    let first = collect("added", "requirements", "entry");
    format!("def run(options):\n{first}{second}    apply(options, added, removed)\n")
}

#[test]
fn copies_are_cut_the_same_way() {
    // The names, the constant and the attribute of `options` differ.
    let source = twice(&collect("removed", "deprecated", "text"));
    assert_eq!(ranges(&source), [(2, 12), (13, 23)]);
}

#[test]
fn a_different_step_is_not_a_copy() {
    let copy = collect("removed", "deprecated", "text");
    let copies = ranges(&twice(&copy));
    for (from, to) in [
        ("clean(", "sort("),
        ("output[family].update", "output[family].add"),
        ("if not names", "if names"),
        ("output.items()", "output.values()"),
    ] {
        let changed = copy.replace(from, to);
        assert_ne!(changed, copy);
        assert_ne!(ranges(&twice(&changed)), copies, "{to}");
    }
}

#[test]
fn a_few_similar_lines_stay() {
    let source = "def show(first, second):
    width = measure(first)
    print(width)
    print(first)
    height = measure(second)
    print(height)
    print(second)
";
    assert!(ranges(source).is_empty());
}

/// Two operations with the same lines. Neither needs the other.
const TWO_LISTS: &str = "def show(options):
    entries = clean(options.added)
    first = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            first.append(parts[0])
    apply(options, first)
    entries = clean(options.removed)
    second = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            second.append(parts[0])
    apply(options, second)
    return options
";

#[test]
fn two_operations_never_share_a_helper() {
    let findings = analyze_longer(TWO_LISTS, 5);
    for op in findings
        .iter()
        .flat_map(|finding| finding.plans.iter())
        .flatten()
    {
        assert!(op.end <= 8 || op.start >= 9, "{op:?}");
    }
    assert_eq!(ranges(TWO_LISTS).len(), 2);
}

#[test]
fn only_copies_of_nine_lines_earn_more() {
    // Only the second step includes the line that uses its list.
    assert_eq!(ranges(TWO_LISTS), [(2, 7), (9, 15)]);
    let source = TWO_LISTS.replace(
        "        if parts[1:]:\n",
        "        report(entry)\n        report(parts)\n        if parts[1:]:\n",
    );
    assert_eq!(ranges(&source), [(2, 10), (11, 19)]);
}

#[test]
fn a_single_value_between_two_steps_keeps_them_apart() {
    let source = std::fs::read_to_string(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../experiments/cases/github-pull-request/source.py"
    ))
    .unwrap();
    let found = ranges(&source);
    assert!(found.contains(&(18, 28)), "{found:?}");
    assert!(found.contains(&(29, 41)), "{found:?}");
}

/// Fill `names` in one loop, then `paths` in another.
const TWO_COLLECTIONS: &str = "def find(directories):
    names = set()
    for root in directories:
        for path in walk(root):
            try:
                found = parse(path)
            except SyntaxError:
                continue
            for name in found:
                text = name.lower()
                if text not in SKIPPED:
                    names.add(text)
    paths = set()
    for name in names:
        try:
            module = load(name)
        except ImportError:
            continue
        if not module:
            report(name)
            continue
        location = module.origin
        if location:
            full = resolve(location)
            if full not in IGNORED:
                paths.add(full)
    return paths
";

#[test]
fn a_long_last_step_joins_the_helper_before_it() {
    assert_eq!(ranges(TWO_COLLECTIONS), [(2, 12), (13, 27)]);
}

#[test]
fn a_last_step_needs_a_helper_right_before_it() {
    let source = |between: &str| {
        format!(
            "def describe(package):
    names = []
    for path in walk(package.root):
        text = read(path)
        if not text:
            continue
        for word in text.split():
            name = word.lower()
            if name not in SKIPPED:
                names.append(name)
{between}    counts = {{}}
    for name in names:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts
"
        )
    };
    assert_eq!(ranges(&source("")), [(2, 10), (11, 17)]);
    // A line that stays in the caller comes between the two steps.
    let found = ranges(&source("    package.close()\n"));
    assert!(found.contains(&(2, 10)), "{found:?}");
    assert!(!found.contains(&(12, 18)), "{found:?}");
}

#[test]
fn a_short_last_step_only_joins_a_helper_that_feeds_it() {
    let source = std::fs::read_to_string(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../experiments/cases/repository-url/source.py"
    ))
    .unwrap();
    assert_eq!(ranges(&source), [(10, 19), (20, 25)]);

    // The ending now needs a second value, which the helper does not give.
    let ending = "return list(origin.urls)[0]";
    assert!(source.contains(ending));
    let wider = source.replace(ending, "return choose(origin.urls, package)");
    assert_eq!(ranges(&wider), [(10, 19)]);
}

/// Lines 2 to 11 collect `names`, and `ending` follows them.
fn collected(ending: &str) -> String {
    format!(
        "def summarize(package, limit):
    names = []
    for path in walk(package.root):
        try:
            text = read(path)
        except OSError:
            continue
        for word in text.split():
            name = word.lower()
            if name not in SKIPPED:
                names.append(name)
{ending}"
    )
}

/// A last step of seven lines.
const FIRST_NAMES: &str = "    counts = {}
    for name in names:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts
";

#[test]
fn a_last_step_can_end_in_any_block() {
    for (ending, end) in [
        (FIRST_NAMES, 18),
        (
            "    try:
        first = min(names)
        rest = names[1:]
        return combine(first, rest)
    except ValueError:
        return None
",
            17,
        ),
        (
            "    with open(TARGET) as target:
        first = min(names)
        rest = names[1:]
        size = len(rest)
        target.write(first)
        return combine(first, size)
",
            17,
        ),
        (
            "    first = min(names)
    rest = names[1:]
    if rest:
        total = len(rest)
        return combine(first, total)
    return first
",
            17,
        ),
    ] {
        let source = collected(ending);
        assert_eq!(ranges(&source), [(2, 11), (12, end)], "{source}");
    }
}

#[test]
fn a_last_step_needs_six_lines() {
    let short = FIRST_NAMES.replace("        if first in counts:\n            continue\n", "");
    assert_eq!(short.lines().count(), 5);
    assert!(!ranges(&collected(&short)).contains(&(12, 16)));
}

#[test]
fn a_last_step_that_needs_more_or_nothing_gets_no_credit() {
    let more = FIRST_NAMES.replace("in counts", "in limit");
    assert!(!ranges(&collected(&more)).contains(&(12, 18)));
    // This ending has nothing to do with the names.
    let nothing = FIRST_NAMES.replace("in names", "in NAMES");
    assert!(!ranges(&collected(&nothing)).contains(&(12, 18)));
}

#[test]
fn no_alternative_has_a_last_step_that_only_costs() {
    let findings = analyze_longer(&collected(FIRST_NAMES), 999);
    for plan in &findings[0].plans {
        let mut ops = plan.iter();
        if let Some(at) = ops.position(|op| (op.start, op.end) == (12, 18)) {
            assert!(at > 0 && plan[at - 1].end == 11, "{plan:?}");
        }
    }
}
