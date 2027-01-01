//! A terminal rewrite can own a local binding and every call of its closure.
use wanna_split::splits::planner::analyze;

const INDEX: &str = "def index(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]
";

#[test]
fn own_the_alias_callback_and_both_eager_rewrites_together() {
    let findings = analyze(INDEX, 1).unwrap();
    let [outer] = findings.as_slice() else {
        panic!("{findings:?}")
    };
    assert_eq!(outer.function, "index");
    let [op] = outer.plans[0].as_slice() else {
        panic!("{outer:?}")
    };
    assert_eq!((op.start, op.end), (3, 16));
    assert_eq!(op.inputs, ["book"]);
    assert!(op.outputs.is_empty() && !op.checks);
    assert_eq!(op.hidden, ["chapter", "link", "titles"]);
    let json = serde_json::to_value(op).unwrap();
    assert_eq!(json["owned_closure"]["name"], "link");
    assert_eq!(
        json["owned_closure"]["captures"],
        serde_json::json!(["book", "titles"])
    );
}
