//! A returned mapping can have several independently populated sections.
use read_that_back::splits::planner::analyze;

const EXPORT: &str = "def export(self, folder):
    document = load_template()

    header = document['header']
    header['name'] = self.name
    match = parse(self.contact)
    if match is None:
        raise ValueError(self.contact)
    else:
        entry = {'name': match.name}
        if email := match.email:
            entry['email'] = email
        header['contacts'].append(entry)

    if folder:
        target = folder / self.filename
        resolved = target.resolve()
        if resolved.exists():
            header['link'] = self.filename
        else:
            del header['link']

    for key, spec in self.required.items():
        value = encode(key, spec)
        header['fields'].append(value.text())

    details = document['extra']['details']
    labels = self.get_labels()
    if labels:
        details['labels'].append(labels)
    else:
        del details['labels']

    if self.optional:
        for key, spec in self.optional.items():
            value = encode(key, spec)
            document['groups']['extra'].append(value.text())
    else:
        del document['groups']

    if not details:
        del document['extra']['details']
    if not document['extra']:
        del document['extra']

    summary = Table()
    version = ''
    if MIN_VERSION:
        version += MIN_VERSION
    if MAX_VERSION:
        if version:
            version += ','
        version += MAX_VERSION
    summary['version'] = version
    summary['format'] = 'csv'

    document['summary'] = summary
    return document
";

#[test]
fn update_two_fields_in_place_then_build_the_last_value() {
    let found = analyze(EXPORT, 1).unwrap();
    let [header, details, summary] = found[0].plans[0].as_slice() else {
        panic!("{found:?}");
    };
    assert_eq!((header.start, header.end), (4, 25));
    assert_eq!(header.inputs, ["document", "folder", "self"]);
    assert_eq!((details.start, details.end), (27, 44));
    assert_eq!(details.inputs, ["document", "self"]);
    for op in [header, details] {
        assert_eq!(op.mutates, ["document"]);
        assert!(op.outputs.is_empty());
        // Both loops reuse these spellings for independent temporaries.
        assert!(op
            .hidden
            .iter()
            .all(|n| !matches!(n.as_str(), "key" | "spec" | "value")));
    }
    assert_eq!(
        header.hidden,
        ["email", "entry", "header", "match", "resolved", "target"]
    );
    assert_eq!(details.hidden, ["details", "labels"]);
    assert_eq!((summary.start, summary.end), (46, 55));
    assert_eq!(summary.outputs, ["summary"]);
    assert!(summary.inputs.is_empty() && summary.mutates.is_empty());
}

fn edits(source: &str) -> Vec<usize> {
    analyze(source, 3)
        .unwrap()
        .into_iter()
        .flat_map(|f| f.plans.into_iter().flatten())
        .filter(|op| op.mutates == ["document"])
        .map(|op| op.start)
        .collect()
}

#[test]
fn flat_fields_can_finish_without_pruning_or_another_builder() {
    let source = "def configure(options):
    document = {'plot': {'title': None}, 'table': {'columns': None}}
    graph = document['plot']
    limits = bounds(options.series)
    graph['min'] = limits.low
    graph['max'] = limits.high
    if limits.label:
        graph['title'] = limits.label
    else:
        del graph['title']

    grid = document['table']
    rows = read_rows(options.source)
    grid['size'] = len(rows)
    if rows:
        grid['columns'] = infer_columns(rows)
    else:
        del grid['columns']
    return document
";
    let found = analyze(source, 1).unwrap();
    let [graph, grid] = found[0].plans[0].as_slice() else {
        panic!("{found:?}");
    };
    assert_eq!((graph.start, graph.end), (3, 10));
    assert_eq!((grid.start, grid.end), (12, 18));
    assert_eq!(graph.mutates, ["document"]);
    assert_eq!(grid.mutates, ["document"]);
}

#[test]
fn require_consecutive_sections_on_distinct_keys_and_matching_guarded_deletions() {
    for source in [
        EXPORT.replace("header = document['header']", "header = document['extra']"),
        EXPORT.replace("header = document['header']", "header = document[select()]"),
        EXPORT.replace("details = document", "details = directory"),
        EXPORT.replace("del header['link']", "del header['other']"),
        EXPORT.replace("del document['groups']", "del document['header']"),
        EXPORT.replace("['groups']", "['header']"),
        EXPORT.replace("if not document['extra']", "if not document['groups']"),
        EXPORT.replace(
            "del document['extra']['details']",
            "del document['extra']['other']",
        ),
        EXPORT.replace("details = document", "audit()\n    details = document"),
        EXPORT.replace(
            "labels = self.get_labels()",
            "unused = fetch()\n    labels = self.get_labels()",
        ),
        EXPORT.replace("header['name']", "external['name']"),
        EXPORT.replace("entry = {'name': match.name}", "entry = self.contact"),
        EXPORT.replace(
            "document['summary'] = summary",
            "audit(details)\n    document['summary'] = summary",
        ),
    ] {
        assert!(edits(&source).is_empty(), "{source}");
    }
}

#[test]
fn preserve_the_existing_interface_and_scope_checks() {
    for source in [
        EXPORT.replace("if labels:", "if (details := labels):"),
        EXPORT.replace("if labels:", "if (self := labels):"),
        EXPORT.replace("if labels:", "if (document := labels):"),
        EXPORT.replace("if labels:", "if (labels := locals()):"),
        EXPORT.replace(
            "for key, spec in self.optional",
            "for details, spec in self.optional",
        ),
        EXPORT.replace(
            "summary = Table()",
            "inspect(labels)\n    summary = Table()",
        ),
        EXPORT.replace(
            "summary = Table()",
            "def use_labels():\n        return labels\n    summary = Table()",
        ),
    ] {
        assert!(!edits(&source).contains(&27), "{source}");
    }
}
