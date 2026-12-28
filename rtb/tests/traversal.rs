//! One walk can produce a trail, the next search location and a final match.
use read_that_back::splits::planner::{analyze, render, Style};

const BROWSE: &str = "def browse(root, names, language, user):
    trail = []
    cursor = None
    selected = None
    for name in names:
        parent = cursor if cursor is not None else root
        entries = visible_children(parent, user)
        key = normalize(name, language)
        entry = lookup(entries, key)
        if entry is None:
            raise LookupError(name, trail)
        selected = entry
        trail.append(entry.label)
        if entry.folder is not None:
            cursor = entry.folder

    if selected is None:
        return index(root)
    if selected.is_folder:
        return listing(cursor, trail)
    return preview(selected, trail)
";

#[test]
fn walk_includes_empty_path_defaults_and_leaves_the_display_choice_visible() {
    let findings = analyze(BROWSE, 1).unwrap();
    assert_eq!(findings.len(), 1, "expected a traversal in {findings:?}");
    let plan = &findings[0].plans[0];
    let walk = &plan[0];
    assert_eq!((walk.start, walk.end), (2, 15), "{plan:?}");
    assert_eq!(walk.inputs, ["language", "names", "root", "user"]);
    assert_eq!(walk.outputs, ["cursor", "selected", "trail"]);
    assert_eq!(walk.hidden, ["entries", "entry", "key", "name", "parent"]);
    assert!(walk.appends_to.is_none());
    for style in [Style::Review, Style::Caller, Style::Deep, Style::Outline] {
        let text = render(&findings, style);
        assert!(text.contains("-> cursor, selected, trail"));
        assert!(text.contains("defaults for empty input"));
    }
}

fn no_triple(source: &str) {
    // A smaller helper, for example a lookup inside the loop, may still help.
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.outputs.len() < 3, "{op:?}\n{source}");
        }
    }
}

#[test]
fn sharing_a_loop_or_a_condition_does_not_connect_three_results() {
    for source in [
        BROWSE.replace("trail.append(entry.label)", "trail.append(name)"),
        BROWSE.replace("selected = entry", "selected = entries[0]"),
        // The branch tests entry.folder, but its assignment ignores the match.
        BROWSE.replace("cursor = entry.folder", "cursor = root"),
        // All three values come from the match, but the next lookup ignores the cursor.
        BROWSE.replace("cursor if cursor is not None else root", "root"),
    ] {
        no_triple(&source);
    }
}

#[test]
fn a_walk_needs_defined_results_and_must_not_mutate_an_input() {
    for source in [
        BROWSE.replace("    selected = None\n", ""),
        BROWSE.replace("    cursor = None\n", ""),
        BROWSE.replace("trail = []", "trail = user.history"),
        BROWSE.replace(
            "selected = entry",
            "selected = entry\n        user.append(entry)",
        ),
    ] {
        no_triple(&source);
    }
}

#[test]
fn returning_the_traversal_tuple_alone_leaves_no_caller_job() {
    let (walk, _) = BROWSE.split_once("    if selected is None:").unwrap();
    no_triple(&format!("{walk}    return cursor, selected, trail\n"));
}

#[test]
fn only_a_position_from_the_match_can_guide_the_next_iteration() {
    let no_cursor = BROWSE.replace(
        "        if entry.folder is not None:\n            cursor = entry.folder\n",
        "",
    );
    for source in [
        no_cursor.replace("for name in names", "for cursor, name in names"),
        no_cursor.replace(
            "        parent =",
            "        if user.valid:\n            cursor = user.region\n        parent =",
        ),
        BROWSE
            .replace("cursor if cursor is not None else root", "root")
            .replace("LookupError(name, trail)", "LookupError(name, trail, cursor)"),
        BROWSE.replace(
            "entry = lookup(entries, key)",
            "if user.valid:\n            route = entries\n        else:\n            route = key\n        entry = lookup(route)",
        ),
    ] {
        no_triple(&source);
    }
}

#[test]
fn every_visible_result_must_still_come_from_the_same_step() {
    for source in [
        BROWSE.replace(
            "trail.append(entry.label)",
            "label = entry.label\n        if user.valid:\n            label = user.name\n        trail.append(label)",
        ),
        BROWSE.replace("trail.append(entry.label)", "trail.extend(entry.labels)"),
        BROWSE.replace("trail.append(entry.label)", "trail.append(name for entry in names)"),
        BROWSE.replace("cursor = entry.folder", "cursor = (entry := root)"),
        BROWSE.replace("trail.append", "entry.owner.clear()\n        trail.append"),
        BROWSE.replace("selected = None", "selected = []"),
    ] {
        no_triple(&source);
    }
}

#[test]
fn unrelated_work_and_overwritten_scratch_values_do_not_earn_a_larger_interface() {
    for source in [
        BROWSE.replace(
            "        key =",
            "        extra = log_visit(user)\n        key =",
        ),
        BROWSE.replace("        key =", "        key = audit(user)\n        key ="),
        BROWSE.replace(
            "        selected = entry",
            "        stamp = clock()\n        selected = entry",
        ),
        BROWSE.replace("cursor = None", "cursor = trail"),
    ] {
        no_triple(&source);
    }
}

#[test]
fn a_walk_can_notify_the_new_position_before_the_next_lookup() {
    let source = "def browse(root, names, service):
    position = root
    result = None
    path = []
    for part in names:
        item = service.find(position, part)
        if item is None:
            raise ValueError(part, path)
        result = item
        path.append(item.name)
        child = item.group()
        if child is not None:
            child.prepare.emit()
            position = child
    if result is None:
        return empty()
    return show(position, result, path)
";
    let findings = analyze(source, 1).unwrap();
    let step = &findings[0].plans[0][0];
    assert_eq!((step.start, step.end), (2, 14));
    assert_eq!(step.outputs, ["path", "position", "result"]);
    no_triple(&source.replace("child.prepare.emit()", "service.notify(child)"));
}
