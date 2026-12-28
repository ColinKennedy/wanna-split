//! A dispatcher can delegate the whole collection policy for one input shape.
use read_that_back::splits::planner::analyze;

const GROUPS: &str = "def labels(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names
";

#[test]
fn one_branch_returns_the_collection_even_if_other_paths_reuse_its_spelling() {
    let found = analyze(GROUPS, 3).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}");
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}");
    };
    assert_eq!((op.start, op.end), (4, 10));
    assert_eq!(op.inputs, ["batch"]);
    assert_eq!(op.hidden, ["group"]);
    assert_eq!(op.returns.as_deref(), Some("names"));
    assert!(op.outputs.is_empty() && op.children.is_empty());
    assert!(op.appends_to.is_none());
}

const SPANS: &str = "def fields(source):
    if source.structured:
        chunks: list[str] = []
        for span in source.spans:
            if span.is_scalar:
                chunks.append(span.text)
            else:
                chunks.extend(decode(span))
        return chunks
    return read_fields(source)
";

#[test]
fn explicit_alternatives_on_the_item_can_build_a_list() {
    let (branch, _) = SPANS.rsplit_once("    return read_fields(source)").unwrap();
    let otherwise = branch.replace(
        "if source.structured:",
        "if not source.structured:\n        return read_fields(source)\n    else:",
    );
    for (source, first) in [
        (SPANS.to_owned(), 3),
        (SPANS.replace("= []", "= list()"), 3),
        (otherwise, 5),
    ] {
        let found = analyze(&source, 1).unwrap();
        let [finding] = found.as_slice() else {
            panic!("{source}\n{found:?}");
        };
        let op = &finding.plans[0][0];
        assert_eq!((op.start, op.end), (first, first + 6));
        assert_eq!(op.hidden, ["chunks", "span"]);
        assert_eq!(op.returns.as_deref(), Some("chunks"));
    }
}

fn no_direct_collection(source: &str) {
    for finding in analyze(source, 5).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.returns.is_none(), "{op:?}\n{source}");
        }
    }
}

#[test]
fn require_a_separate_decision_and_a_whole_branch() {
    let (_, body) = SPANS.split_once("    if source.structured:\n").unwrap();
    let (builder, _) = body.split_once("    return read_fields").unwrap();
    let helper = format!("def _fields(source):\n{builder}");
    assert!(analyze(&helper, 3).unwrap().is_empty());
    for source in [
        SPANS.replace("if source.structured", "if ENABLED"),
        SPANS.replace("return read_fields(source)", "return []"),
        SPANS.replace("return read_fields(source)", "return source"),
        SPANS.replace(
            "chunks: list[str]",
            "audit(source)\n        chunks: list[str]",
        ),
        SPANS.replace("return chunks", "return tuple(chunks)"),
        SPANS.replace("if span.is_scalar", "if source.prefer_text"),
    ] {
        no_direct_collection(&source);
    }
}

#[test]
fn every_alternative_must_collect_a_value_from_the_same_item() {
    for source in [
        GROUPS.replace("names.add(group.title)", "names.add(DEFAULT)"),
        GROUPS.replace("expand(group, recursive=True)", "group.aliases"),
        GROUPS.replace("expand(group, recursive=True)", "expand(names)"),
        GROUPS.replace("names.update", "batch.update"),
        GROUPS.replace("names.update", "names.remove"),
        GROUPS.replace("group.title", "expand(group, recursive=True)"),
        GROUPS.replace("except AttributeError:", "except:"),
        GROUPS.replace("names.update", "audit(group)\n                names.update"),
        GROUPS.replace("group.title", "(last := group.title)"),
        GROUPS.replace("group.title", "filter_names(names, group)"),
        SPANS.replace("decode(span)", "decode([span for span in source.extra])"),
    ] {
        no_direct_collection(&source);
    }
}

#[test]
fn require_a_fresh_collection_and_recognized_constructors() {
    for source in [
        GROUPS.replace("= set()", "= cached"),
        GROUPS.replace("= set()", "= set(seed)"),
        format!("from storage import set\n{GROUPS}"),
        format!("list = shared\n{}", SPANS.replace("= []", "= list()")),
    ] {
        no_direct_collection(&source);
    }
}
