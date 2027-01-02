//! One walk can produce a trail, the next search location and a final match.
use wanna_split::splits::planner::{analyze, render, Style};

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
