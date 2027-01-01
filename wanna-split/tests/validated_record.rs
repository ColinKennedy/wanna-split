//! Build and validate a record before looking up its destination.
use wanna_split::splits::planner::{analyze, render, Style};

const RECORD: &str = r#"def configure(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)

    options = Table.create()
    bounds = ""
    if MIN is not None:
        bounds = ">=" + MIN
    if MAX is not None:
        if bounds:
            bounds += ","
        bounds += "<" + MAX
    options["requires"] = ["runtime" + bounds]
    options["backend"] = "local"
    data["options"] = options
    return data
"#;

#[test]
fn return_the_complete_record_before_the_caller_evaluates_the_destination() {
    let findings = analyze(RECORD, 1).unwrap();
    let [record, options] = findings[0].plans[0].as_slice() else {
        panic!("{findings:?}")
    };
    assert_eq!((record.start, record.end), (3, 10));
    assert_eq!(record.inputs, ["self"]);
    assert_eq!(record.outputs, ["entry"]);
    assert_eq!(record.hidden, ["parts", "region"]);
    assert_eq!(record.caller_append.as_deref(), Some(r#"data["entries"]"#));
    assert!(record.mutates.is_empty() && record.appends_to.is_none());
    assert_eq!((options.start, options.end), (12, 21));
    assert_eq!(options.outputs, ["options"]);
    assert!(options.caller_append.is_none());
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        let report = render(&findings, style);
        assert!(report.contains("repeated lookups"), "{report}");
        assert!(
            report.contains(r#"data["entries"].append(entry)"#),
            "{report}"
        );
    }
}

#[test]
fn renamed_bindings_and_a_direct_list_keep_the_same_boundary() {
    let source = r#"def add_location(token, rows):
    log(token)
    parsed = decode(token)
    if parsed is None:
        raise LookupError(token)
    else:
        row = {"code": parsed.get("id")}
        if label := parsed.get("label"):
            row["label"] = label
        rows.append(row)
    return len(rows)
"#;
    let findings = analyze(source, 1).unwrap();
    let record = &findings[0].plans[0][0];
    assert_eq!(record.inputs, ["token"]);
    assert_eq!(record.outputs, ["row"]);
    assert_eq!(record.hidden, ["label", "parsed"]);
    assert_eq!(record.caller_append.as_deref(), Some("rows"));
}
