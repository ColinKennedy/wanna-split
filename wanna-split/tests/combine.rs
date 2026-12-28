//! Which suggestion wins: a recognized operation, evidence or a mere shape.
use wanna_split::splits::planner::analyze;

/// Every range in the first few plans.
fn ranges(source: &str) -> Vec<(usize, usize)> {
    let findings = analyze(source, 5).unwrap();
    let plans = findings.into_iter().flat_map(|finding| finding.plans);
    plans.flatten().map(|op| (op.start, op.end)).collect()
}

/// Start a function with calls that stay in it, so `body` is less of the whole.
fn after_calls(calls: usize, body: &str) -> String {
    let calls = "    prepare()\n".repeat(calls);
    format!("def handle(package, clock, options):\n{calls}{body}")
}

/// Its first five lines answer the caller.
const REPORT: &str = "    if options.failed:
        problems = find_problems(package)
        lines = [describe(problem) for problem in problems]
        text = '-'.join(lines)
        return Report(problems, lines, text)
    package.refresh()
    return package.summary
";

#[test]
fn a_short_function_needs_more_than_evidence() {
    assert!(ranges(&after_calls(0, REPORT)).is_empty());
    assert_eq!(ranges(&after_calls(12, REPORT)), [(15, 18)]);
}

#[test]
fn a_recognized_operation_beats_evidence() {
    let clock = "    check_timezone(clock)
    hour, minute = unpack(options.time)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute
";
    let source = after_calls(9, &REPORT.replace("    package.refresh()\n", clock));
    assert_eq!(ranges(&source), [(17, 20)]);
    // One value now goes elsewhere, so nobody recognizes the update.
    let other = source.replace("clock.elapsed", "elapsed");
    assert_eq!(ranges(&other), [(12, 15)]);
}

#[test]
fn a_helper_is_never_almost_the_whole_function() {
    let body = "    for entry in package.entries:
        path = entry.path
        root = path.parent
        if root.name in HIDDEN:
            continue
        marker = root / NAME
        marker.touch()
        size = len(marker.name)
        if size > LIMIT:
            report(marker)
            continue
        owner = root.owner()
        label = owner.title()
        show(marker, label)
        if label in KNOWN:
            count(label)
            save(marker)
            register(label)
";
    assert!(!ranges(&after_calls(1, body)).contains(&(3, 20)));
    assert!(ranges(&after_calls(6, body)).contains(&(8, 25)));
}

#[test]
fn an_error_stays_with_the_handler_right_around_it() {
    let body = "    try:
        path = package.path
        document = parse(path)
        table = document.table
        if not table:
            raise Missing(package)
        title = table.title.strip()
    except Missing:
        title = package.name
    return check(title)
";
    let source = after_calls(9, body);
    // The helper can hold both, but not the error alone.
    assert!(ranges(&source).contains(&(11, 19)));
    assert!(!ranges(&source).contains(&(12, 17)));
    let several = source.replace("except Missing", "except (KeyError, Missing)");
    assert!(!ranges(&several).contains(&(12, 17)));
    let unrelated = source.replace("except Missing", "except KeyError");
    assert!(ranges(&unrelated).contains(&(12, 17)));
}

#[test]
fn a_default_moves_with_the_branches_that_replace_it() {
    let body = "    owner = None
    if options.fast:
        path = package.path
        document = parse(path)
        owner = document.owner
    elif options.slow:
        table = scan(package)
        owner = table.owner
    save(package, owner)
    return check(owner)
";
    let found = ranges(&after_calls(7, body));
    assert!(found.contains(&(9, 16)), "{found:?}");
    assert!(!found.contains(&(10, 16)), "{found:?}");
}

#[test]
fn a_shape_fills_the_gap_that_evidence_leaves() {
    let source = std::fs::read_to_string(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../experiments/cases/pip-options/source.py"
    ))
    .unwrap();
    // Evidence speaks for the first range only.
    assert_eq!(ranges(&source)[..3], [(3, 8), (9, 18), (19, 21)]);
}

#[test]
fn an_unread_receipt_stays_before_the_choice() {
    let body = "    receipt = submit(package)
    if package.express:
        owner = lookup(package)
    else:
        owner = package.owner
    notify(owner)
    return package
";
    let source = after_calls(12, body);
    assert!(!ranges(&source).contains(&(14, 18)));
    // The receipt now determines which owner to notify.
    let connected = source.replace("package.express", "receipt.express");
    assert!(ranges(&connected).contains(&(14, 18)));
}

#[test]
fn a_callback_keeps_a_binding_assigned_by_its_sibling() {
    // The annotation binds settings in the enclosing function. Only the
    // sibling writes it, so the outer trace has no assignment to record.
    let calls = "        prepare()\n".repeat(13);
    let source = format!(
        "def make_callbacks():
    settings: Settings
    def configure(new_settings):
        nonlocal settings
        settings = new_settings
    def publish():
{calls}        raw = settings.name
        clean = raw.strip()
        label = clean.lower()
        save(label)
    return configure, publish
"
    );
    assert!(!ranges(&source).contains(&(20, 22)));
    let explicit = source.replace("def publish():", "def publish(settings):");
    assert!(ranges(&explicit).contains(&(20, 22)));
}
