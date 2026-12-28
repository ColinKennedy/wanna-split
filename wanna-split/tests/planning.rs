//! Exercise the new planner independently of reading-time scores and model calls.
use wanna_split::splits::planner::evidence::names::survey;
use wanna_split::splits::planner::{analyze, render, Operation, Style};

const SHIPPING: &str = include_str!("../../experiments/cases/shipping/source.py");

fn ranges(operations: &[Operation]) -> Vec<(usize, usize)> {
    operations.iter().map(|op| (op.start, op.end)).collect()
}

#[test]
fn keeps_final_pricing_in_the_caller() {
    let findings = analyze(SHIPPING, 1).unwrap();
    let plan = &findings[0].plans[0];
    assert_eq!(ranges(plan), [(2, 9), (11, 18)]);
    assert_eq!(plan[0].outputs, ["rate"]);
    assert_eq!(plan[1].outputs, ["kilograms"]);
    assert!(plan[1].hidden.iter().any(|name| name == "grams"));
    for op in plan {
        assert!(op.inputs.iter().any(|name| name == "order"));
        assert!(op.inputs.iter().any(|name| name == "carrier"));
        assert!(op.hidden.iter().all(|name| !op.inputs.contains(name)));
    }
}

#[test]
fn deeper_display_reveals_the_inner_weight_sum() {
    let findings = analyze(SHIPPING, 1).unwrap();
    let weight = &findings[0].plans[0][1];
    let sum = weight
        .children
        .iter()
        .find(|op| op.outputs == ["grams"])
        .unwrap();
    assert_eq!((sum.start, sum.end), (11, 15));
    assert_eq!(sum.inputs, ["order"]);
    assert!(sum.hidden.iter().all(|name| weight.hidden.contains(name)));
    assert!(!render(&findings, Style::Caller).contains("Lines 11-15"));
    assert!(render(&findings, Style::Deep).contains("Lines 11-15"));
}

#[test]
fn alternatives_keep_the_best_plan_first_and_each_plan_disjoint() {
    let first = analyze(SHIPPING, 1).unwrap();
    assert_eq!(first[0].plans.len(), 1);
    let alternatives = analyze(SHIPPING, 3).unwrap();
    let plans = &alternatives[0].plans;
    assert!((2..=3).contains(&plans.len()));
    assert_eq!(ranges(&first[0].plans[0]), ranges(&plans[0]));
    for (index, plan) in plans.iter().enumerate() {
        assert!(plan.windows(2).all(|pair| pair[0].end < pair[1].start));
        assert!(plans[..index]
            .iter()
            .all(|other| ranges(other) != ranges(plan)));
    }
    assert!(render(&alternatives, Style::Ranges).contains("Choose at most one plan"));
}

#[test]
fn guards_can_hide_no_names() {
    let src = include_str!("../../experiments/cases/booking/source.py");
    let findings = analyze(src, 1).unwrap();
    let guard = &findings[0].plans[0][0];
    assert_eq!((guard.start, guard.end), (2, 7));
    assert!(guard.checks);
    assert_eq!(guard.inputs, ["request"]);
    assert!(guard.hidden.is_empty() && guard.outputs.is_empty());
}

#[test]
fn related_outputs_share_internal_producers() {
    let src = "def show(package):
    path = package.path
    content = path.read_text()
    document = parse(content)
    name = document['name']
    version = document['version']

    return display(name, version)
";
    let findings = analyze(src, 3).unwrap();
    assert!(
        findings[0].plans.iter().flatten().any(|op| {
            op.outputs == ["name", "version"] && op.hidden.contains(&"document".to_owned())
        }),
        "{findings:?}"
    );
}

#[test]
fn one_common_input_does_not_join_two_results() {
    let src = "def show(package):
    path = package.path
    content = path.read_text()
    name = parse_name(content)
    tags = package.tags
    latest = max(tags)
    version = parse_version(latest)
    return display(name, version)
";
    let findings = analyze(src, 3).unwrap();
    assert_eq!(ranges(&findings[0].plans[0]), [(2, 4), (5, 7)]);
    assert!(findings[0]
        .plans
        .iter()
        .flatten()
        .all(|op| op.outputs.len() == 1));
}

#[test]
fn two_results_do_not_share_reassigned_scratch_variables() {
    let source = "def run(args):
    data = args.add
    names = []
    for entry in data:
        part = parse(entry)
        names.append(part.name)
    add = tuple(names)
    data = args.drop
    names = []
    for entry in data:
        part = parse(entry)
        names.append(part.name)
    drop = tuple(names)
    return apply(add, drop)
";
    for plan in analyze(source, 10).unwrap().iter().flat_map(|f| &f.plans) {
        assert!(plan.iter().all(|op| op.outputs.len() < 2), "{plan:?}");
    }
}

#[test]
fn a_default_stays_with_its_result_even_if_the_branches_always_replace_it() {
    let code = "def matches(source):
    supplied = ''
    primary = source.headers.get('token', '')
    if primary:
        supplied = primary.strip()
    else:
        query = parse(source.query)
        supplied = query.get('token', '')
    return verify(supplied)
";
    let findings = analyze(code, 1).unwrap();
    assert_eq!(ranges(&findings[0].plans[0]), [(2, 8)]);
    let other = code.replace("supplied = ''", "supplied = unrelated()");
    let findings = analyze(&other, 3).unwrap();
    assert!(findings[0].plans.iter().flatten().all(|op| op.start > 2));
}

#[test]
fn recursion_stays_visible_beside_its_termination_condition() {
    let source = "def describe(node):
    raw = node.label
    name = raw.strip()
    line = name.title()
    if not node.children:
        return [line]
    lines = [line]
    for child, prefix in node.children:
        lines.extend(describe(child))
    return lines
";
    for src in [
        source.to_owned(),
        source
            .replace("describe(node)", "describe(self, node)")
            .replace("describe(child)", "self.describe(child)"),
    ] {
        let findings = analyze(&src, 10).unwrap();
        assert_eq!(ranges(&findings[0].plans[0]), [(2, 4)]);
        assert!(findings[0].plans.iter().flatten().all(|op| op.end < 9));
    }
}

#[test]
fn interleaved_operations_cannot_be_reordered() {
    let src = "def show(package):
    path = package.path
    tags = package.tags
    content = path.read_text()
    latest = max(tags)
    name = parse_name(content)
    version = parse_version(latest)
    return display(name, version)
";
    assert!(analyze(src, 3).unwrap().is_empty());
}

#[test]
fn renaming_locals_does_not_move_boundaries() {
    let renamed = SHIPPING
        .replace("kilograms", "kg")
        .replace("compact", "normalized_uppercase_postal_code")
        .replace("raw_code", "d");
    let boundaries = |source| {
        analyze(source, 3).unwrap()[0]
            .plans
            .iter()
            .map(|plan| ranges(plan))
            .collect::<Vec<_>>()
    };
    assert_eq!(boundaries(SHIPPING), boundaries(&renamed));
}

#[test]
fn dynamic_scope_blocks_extraction_and_a_returned_generator_does_not() {
    let ending = "return max(cost, carrier[\"minimum\"])";
    let source = SHIPPING.replace(ending, "return locals ()");
    assert!(analyze(&source, 3).unwrap().is_empty());
    let source = SHIPPING.replace(ending, "return (rate for _ in items)");
    let findings = analyze(&source, 1).unwrap();
    assert_eq!(ranges(&findings[0].plans[0]), [(2, 9), (11, 18)]);
}

#[test]
fn a_range_cannot_take_a_value_that_delayed_code_reads_too_early() {
    let ending = "return max(cost, carrier[\"minimum\"])";
    for expression in ["lambda: rate", "(rate for _ in items)"] {
        // Nothing replaces the rate before it is read, so a helper can find it.
        let source = SHIPPING.replace(ending, &format!("return {expression}"));
        let movable = survey(&source).unwrap();
        assert!(movable.iter().any(|r| (r.start, r.end) == (2, 9)));
        // Here the delayed code has to see a rate that is only found later.
        let source = source.replacen(
            "    destination =",
            &format!("    rate = 0\n    delayed = {expression}\n    destination ="),
            1,
        );
        for range in survey(&source).unwrap() {
            let takes_delayed = (range.start..=range.end).contains(&3);
            assert!(
                range.end < 3 || takes_delayed || range.outputs != ["rate"],
                "{expression}: {range:?}"
            );
        }
    }
}

#[test]
fn a_delayed_rate_read_protects_its_binding_but_not_the_weight_calculation() {
    let source = SHIPPING.replace(
        "return max(cost, carrier[\"minimum\"])",
        "return lambda: rate",
    );
    let findings = analyze(&source, 10).unwrap();
    let plans = &findings[0].plans;
    assert!(plans[0].iter().any(|op| op.outputs == ["kilograms"]));
    assert!(plans.iter().flatten().all(|op| op.end < 9 || op.start > 9));
}

#[test]
fn repeated_declarations_do_not_become_helpers() {
    let src = "def configure(parser):
    parser.add_argument('--output')
    parser.add_argument('--mode')
    parser.add_argument('--color')
    return parser
";
    let findings = analyze(src, 3).unwrap();
    assert!(findings.is_empty());
    assert!(render(&findings, Style::Deep).is_empty());
}

#[test]
fn a_line_report_cannot_accidentally_move_an_extra_statement() {
    let source = "def f(item):\n    log(); raw = item.name; clean = raw.strip(); label = clean.upper()\n    return label\n";
    assert!(analyze(source, 1).unwrap().is_empty());
}

fn manifest_reader(ending: &str) -> String {
    format!(
        r#"def load_title(package):
    """Read the package title."""
    path = package.manifest
    document = parse(path.read_text())
    title = document["title"]
    {ending}
"#
    )
}

#[test]
fn no_alternative_moves_everything_but_the_docstring_and_return() {
    for ending in [
        "return title",
        "label = title\n    return label",
        "label = title\n    result = label\n    return result",
    ] {
        let source = manifest_reader(ending);
        for finding in analyze(&source, 10).unwrap() {
            for plan in &finding.plans {
                assert!(
                    !plan.iter().any(|op| op.start == 3 && op.end >= 5),
                    "{source}\n{plan:?}"
                );
            }
        }
    }
}

#[test]
fn a_real_decision_or_transformation_can_remain_in_the_return() {
    for ending in [
        "return title or package.name",
        "return title.upper()",
        "return format_heading(title)",
    ] {
        let source = manifest_reader(ending);
        let findings = analyze(&source, 1).unwrap();
        assert_eq!(findings.len(), 1, "{source}");
        let plan = &findings[0].plans[0];
        assert_eq!(ranges(plan), [(3, 5)], "{source}");
        assert_eq!(plan[0].outputs, ["title"]);
    }
}

#[test]
fn a_nested_helper_cannot_leave_only_argument_setup_and_an_alias() {
    let source = "def display(package):
    path = package.manifest

    contents = path.read_text()
    document = parse(contents)
    value = document['title']

    title = value
    return format_heading(title)
";
    let findings = analyze(source, 1).unwrap();
    let plan = &findings[0].plans[0];
    assert_eq!(ranges(plan), [(2, 8)]);
    assert!(!ranges(&plan[0].children).contains(&(4, 6)), "{plan:?}");
}

#[test]
fn links_can_extract_a_stage_without_delegating_both_loops() {
    let source = include_str!("../../experiments/cases/links/source.py");
    let findings = analyze(source, 1).unwrap();
    let plan = &findings[0].plans[0];
    assert_eq!(ranges(plan), [(5, 21)]);
    let children = &plan[0].children;
    assert!(!ranges(children).contains(&(6, 20)), "{children:?}");
    // The first loop resolves packages, the second picks documentation.
    // Either stage alone earns a name. Moving both just forwards the result.
    assert!(
        children.iter().any(
            |op| (op.start <= 7 && op.end == 12 && op.outputs == ["packages"])
                || (op.start == 13 && op.end >= 20 && op.outputs == ["output"])
        ),
        "{children:?}"
    );
}

#[test]
fn deep_guidance_keeps_the_handoff_inside_the_outer_operation() {
    let source = include_str!("../../experiments/cases/links/source.py");
    let findings = analyze(source, 1).unwrap();
    let deep = render(&findings, Style::Deep);
    assert!(deep.contains("outer operation first"));
    assert!(deep.contains("skip a parent, skip its children"));
    let (caller, inner) = deep
        .split_once("Inside the private helper for lines 5-21 only")
        .unwrap();
    assert!(caller.contains("Calls in get_missing_intersphinx_mappings"));
    assert!(!caller.contains("-> packages"));
    assert!(inner.contains("Keep packages in this helper."));
    assert!(deep.contains("\nWS201 Lines 5-21: (package) -> links\n"));
    assert!(deep.contains("\n  WS201 Lines 5-12: (package) -> packages\n"));
    assert!(deep.contains("\n  WS201 Lines 13-20: (packages) -> output\n"));
    assert!(!render(&findings, Style::Review).contains("-> packages"));
}
