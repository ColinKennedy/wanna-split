//! Tell values that stay inside a range from names that the caller still needs.
mod common;

use read_that_back::splits::planner::analyze;
use read_that_back::splits::planner::evidence::names::{survey, Evidence, Range};

fn range(source: &str, start: usize, end: usize) -> Range {
    survey(source)
        .unwrap()
        .into_iter()
        .find(|r| (r.start, r.end) == (start, end))
        .unwrap_or_else(|| panic!("lines {start}-{end} cannot move"))
}

fn evidence(source: &str, start: usize, end: usize) -> Evidence {
    range(source, start, end).evidence
}

const TWO_STEPS: &str = "def install(plugin, theme):
    path = locate(plugin)
    name = path.stem
    first = load(name, path)
    path = locate(theme)
    name = path.stem
    second = load(name, path)
    return combine(first, second)
";

#[test]
fn separate_values_of_one_name_are_private_to_their_steps() {
    for (start, end) in [(2, 4), (5, 7)] {
        let found = evidence(TWO_STEPS, start, end);
        assert_eq!(found.reused, ["name", "path"]);
        assert!(found.forgotten.is_empty());
    }
    let both = evidence(TWO_STEPS, 2, 7);
    assert_eq!(both.forgotten, ["name", "path"]);
    assert!(both.reused.is_empty());
}

#[test]
fn a_value_that_is_read_later_is_an_output() {
    let source = TWO_STEPS.replace("(first, second)", "(first, second, path)");
    let second = range(&source, 5, 7);
    assert_eq!(second.outputs, ["path", "second"]);
    assert_eq!(second.evidence.reused, ["name"]);
    // The first path is still replaced before anything reads it.
    assert_eq!(evidence(&source, 2, 4).reused, ["name", "path"]);
}

#[test]
fn a_value_from_the_previous_pass_is_not_private() {
    let source = "def scan(rows):
    last = None
    for row in rows:
        same = row == last
        last = clean(row)
        report(same, last)
    return rows
";
    let body = range(source, 4, 5);
    assert!(body.inputs.contains(&"last".to_owned()));
    assert!(!body.evidence.reused.contains(&"last".to_owned()));
}

#[test]
fn a_value_that_only_some_paths_replace_is_not_private() {
    let source = "def choose(path, fast):
    name = path.stem
    show(name)
    if fast:
        name = shorten(path)
    label = title(name)
    return label
";
    let found = range(source, 4, 6);
    assert!(found.inputs.contains(&"name".to_owned()));
    assert!(found.evidence.reused.is_empty());
}

#[test]
fn a_replaced_parameter_is_reused_and_never_forgotten() {
    let source = "def show(size, unit):
    size = 3
    text = pad(size)
    return join(text, unit)
";
    let found = evidence(source, 2, 3);
    assert_eq!(found.reused, ["size"]);
    assert!(found.forgotten.is_empty());
}

#[test]
fn an_error_name_that_removes_an_earlier_value_is_not_private() {
    let source = "def read(path, error):
    try:
        text = load(path)
    except OSError as error:
        text = describe(error)
    return text, error
";
    // The caller would still have the old value, so the range cannot move.
    let found = survey(source).unwrap();
    assert!(!found.iter().any(|r| (r.start, r.end) == (2, 5)));
}

const LABEL: &str = "def label(size, bold):
    limit = size * 2
    if limit > 9:
        text = 'large'
    elif limit > 4:
        text = 'medium'
    else:
        text = 'small'
    return style(text, bold)
";

#[test]
fn branches_that_each_give_the_result_choose_it() {
    assert!(evidence(LABEL, 2, 8).chooses_output);
    assert!(evidence(LABEL, 3, 8).chooses_output);
}

#[test]
fn adjusting_a_value_in_a_branch_does_not_choose_it() {
    let once = "def label(size, bold):
    text = str(size)
    if bold:
        text = text.upper()
    return style(text)
";
    assert!(!evidence(once, 2, 4).chooses_output);
    let twice = "def label(text, bold):
    if bold:
        text = text.upper()
    else:
        text = text.lower()
    return style(text)
";
    assert_eq!(range(twice, 2, 5).inputs, ["bold", "text"]);
    assert!(!evidence(twice, 2, 5).chooses_output);
}

#[test]
fn seams_count_places_without_a_shared_value() {
    assert_eq!(evidence(TWO_STEPS, 2, 4).loose_seams, 0);
    // Only the seam between the two steps is loose. Both use path and name,
    // but no value of either name crosses it.
    assert_eq!(evidence(TWO_STEPS, 2, 7).loose_seams, 1);
}

#[test]
fn computed_inputs_and_unfinished_outputs_are_reported() {
    let source = "def total(order, rate):
    amount = order.amount
    fee = amount * rate
    fee = fee + order.extra
    return pay(amount, fee)
";
    let rest = evidence(source, 4, 4);
    assert!(rest.resumes_output);
    assert_eq!(rest.local_inputs, 1);
    let start = evidence(source, 2, 2);
    assert!(!start.resumes_output);
    assert_eq!(start.local_inputs, 0);
}

const DESCRIBE: &str = "def describe(item, width):
    raw = item.name
    clean = raw.strip()
    if clean:
        text = clean
    elif raw:
        text = repr(raw)
    else:
        text = 'unnamed'
    line = text.ljust(width)
    return line + item.suffix
";

#[test]
fn a_helper_ends_where_its_result_is_chosen() {
    let findings = common::analyze_longer(DESCRIBE, 1);
    let plan = &findings[0].plans[0];
    assert_eq!(plan.len(), 1);
    assert_eq!((plan[0].start, plan[0].end), (2, 9));
    assert_eq!(plan[0].outputs, ["text"]);
}

#[test]
fn a_bare_decision_stays_in_the_caller() {
    // Without the limit, there is nothing to hide but the decision itself.
    let plain = LABEL
        .replace("    limit = size * 2\n", "")
        .replace("limit", "size");
    assert!(analyze(&plain, 1).unwrap().is_empty());
}
