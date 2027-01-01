//! All guarded edits apply to the value returned by the first call.
use wanna_split::splits::planner::{analyze, render, Style};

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
