//! All guarded edits apply to the value returned by the first call.
use read_that_back::splits::planner::{analyze, render, Style};

const REVISE: &str = "def publish(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)
";

#[test]
fn keep_the_replacement_and_guarded_edits_together() {
    let found = analyze(REVISE, 3).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (3, 12));
    assert_eq!(op.inputs, ["draft", "title", "trim", "upper"]);
    assert_eq!(op.outputs, ["draft"]);
    assert_eq!(op.hidden, ["caption"]);
    assert!(op.edits_replacement);
    assert!(op.mutates.is_empty());
    let text = render(&found, Style::Review);
    assert!(text.contains("may share"));
}

#[test]
fn a_standalone_constructor_and_direct_fields_work_too() {
    let source = "def export(source, width, rotate):
    image = source.image
    check_format(image)
    image = resize(image)
    if width:
        scale = width / image.width
        image.height = round(image.height * scale)
        image.width = width
    if rotate:
        image.angle = 90
    return encode(image, source.format)
";
    let found = analyze(source, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (4, 10));
    assert_eq!(op.outputs, ["image"]);
}

#[test]
fn a_replacement_does_not_justify_other_effects_or_observable_partial_state() {
    let (_, rest) = REVISE.split_once("draft = book.current\n").unwrap();
    let (work, _) = rest.split_once("    archive").unwrap();
    let indented = work
        .lines()
        .map(|line| format!("    {line}\n"))
        .collect::<String>();
    for source in [
        REVISE.replace("drafts.prepare(draft)", "draft"),
        REVISE.replace("drafts.prepare(draft)", "draft.clone()"),
        REVISE.replace("drafts.prepare(draft)", "drafts.pop(draft)"),
        REVISE.replace("drafts.prepare(draft)", "drafts.prepare(book)"),
        REVISE.replace("draft.preview = None", "title.preview = None"),
        REVISE.replace("draft.preview = None", "draft = None"),
        REVISE.replace("draft.preview = None", "audit(draft)"),
        REVISE.replace("draft.preview = None", "draft.preview = registry.pop()"),
        REVISE.replace("draft.preview = None", "draft.preview = (last := caption)"),
        REVISE.replace("draft.pages[0]", "get_draft().pages[0]"),
        REVISE.replace("draft.pages[0]", "active.pages[0]"),
        REVISE.replace("draft.pages[0] = caption", "draft.pages[0] = title"),
        REVISE.replace("archive(book)", "archive(lambda: draft)"),
        REVISE.replace(
            work,
            &format!("    try:\n{indented}    finally:\n        log(draft)\n"),
        ),
        REVISE.replace(
            work,
            &format!("    try:\n{indented}    except ValueError:\n        log(draft)\n"),
        ),
        REVISE.replace(work, &format!("    with guard():\n{indented}")),
    ] {
        for finding in analyze(&source, 5).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(
                    !(op.inputs.iter().any(|n| n == "draft") && op.outputs == ["draft"]),
                    "{source}\n{op:?}"
                );
            }
        }
    }
}
