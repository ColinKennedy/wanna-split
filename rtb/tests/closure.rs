//! A terminal rewrite can own a local binding and every call of its closure.
use read_that_back::splits::planner::analyze;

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

fn no_owned_closure(source: &str) {
    let line = source
        .lines()
        .position(|s| s.trim().contains("def link("))
        .unwrap()
        + 1;
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.start > line || op.end < line, "{op:?}\n{source}");
        }
    }
}

#[test]
fn leave_escaping_and_shadowed_names_or_additional_captures_in_place() {
    for source in [
        format!("{INDEX}    return link\n"),
        format!("{INDEX}    inspect(titles)\n"),
        INDEX.replace("link(title, page)", "link"),
        INDEX.replace("link(title, page)", "invoke(link, title, page)"),
        INDEX.replace("link(title, page)", "link(titles, page)"),
        INDEX.replace("    book.intro =", "    callback = link\n    book.intro ="),
        INDEX.replace(
            "    book.intro =",
            "    titles = book.more\n    book.intro =",
        ),
        INDEX.replace(
            "    validate(book)",
            "    titles = book.more\n    validate(book)",
        ),
        INDEX.replace(
            "    validate(book)",
            "    link = book.lookup\n    validate(book)",
        ),
        INDEX.replace("    validate(book)", "    book = normalize(book)"),
        INDEX.replace("lookup(text, titles)", "lookup(text, titles, context)"),
        INDEX
            .replace("    validate(book)", "    context = cache()")
            .replace("lookup(text, titles)", "lookup(text, titles, context)"),
        INDEX.replace("for title, page", "for link, page"),
        INDEX.replace("lookup(text, titles)", "chapter(text, titles)"),
        INDEX.replace("page: int", "page: titles"),
        INDEX.replace("book.links.append", "book.headings.append"),
        INDEX.replace("book.intro", "book.links"),
        INDEX.replace(
            "validate(book)",
            "def other():\n        return titles\n    validate(book)",
        ),
        format!("def outer(lookup):\n    {}", INDEX.replace('\n', "\n    ")),
    ] {
        no_owned_closure(&source);
    }
}

#[test]
fn exclude_definition_time_work_delayed_iteration_and_unrelated_effects() {
    for source in [
        INDEX.replace("page: int", "page: int = 0"),
        INDEX.replace("def link(", "@cache\n    def link("),
        INDEX.replace("def link(", "async def link("),
        INDEX.replace("page: int", "page: annotation()"),
        INDEX.replace("return key", "yield key"),
        INDEX.replace("return key", "audit(page)\n        return key"),
        INDEX.replace("return key", "global sink\n        return key"),
        INDEX.replace("return key", "nonlocal titles\n        return key"),
        INDEX.replace("book.links.append", "other.links.append"),
        INDEX.replace(
            "[(link(title, page), page) for title, page in book.intro]",
            "((link(title, page), page) for title, page in book.intro)",
        ),
        INDEX.replace("chapter.notes = [", "book.unrelated = ["),
        INDEX.replace(
            "for note, page in chapter.notes",
            "for note, page in chapter.other",
        ),
        INDEX.replace(
            "chapter.notes = [",
            "notify(chapter)\n        chapter.notes = [",
        ),
    ] {
        no_owned_closure(&source);
    }
}
