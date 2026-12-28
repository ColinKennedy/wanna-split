//! Build and validate a record before looking up its destination.
use read_that_back::splits::planner::{analyze, render, Style};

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

#[test]
fn require_one_private_lookup_a_raising_miss_and_one_unconditional_publication() {
    for (old, new) in [
        ("parts is None", "self.source is None"),
        ("parts is None", "parts is not None"),
        ("raise FormatError", "return FormatError"),
        ("raise FormatError", "warn(data)\n        raise FormatError"),
        ("bad source {self.source}", "bad source {data}"),
        (
            "bad source {self.source}",
            "bad source {[data for data in data]}",
        ),
        ("else:", "elif self.enabled:"),
        ("PATTERN.parse(self.source)", "PATTERN.parse(data)"),
        ("PATTERN.parse", "self.cache.pop"),
        ("parts.read", "parts.pop"),
        (
            "bad source {self.source}",
            "bad source {self.sources.pop()}",
        ),
        ("parts.read(\"location\")", "another.read(\"location\")"),
        ("parts.read(\"location\")", "parts.read(\"title\")"),
        ("entry[\"region\"]", "entry[\"title\"]"),
        ("entry[\"region\"]", "data[\"region\"]"),
        (" = region", " = other"),
        (".append(entry)", ".append(parts)"),
        (".append(entry)", ".append(entry, region)"),
        (".append(entry)", ".append(entry); notify()"),
        (".append(entry)", ".append(entry)\n        flush()"),
        ("data[\"entries\"]", "data[choose()]"),
        ("return data", "return data, parts"),
        ("return data", "return data, region"),
        ("return data", "return data, entry"),
        (
            "return data",
            "def capture():\n        return parts\n    return data",
        ),
        ("    parts =", "    global parts\n    parts ="),
    ] {
        let source = RECORD.replace(old, new);
        assert_ne!(source, RECORD);
        for finding in analyze(&source, 10).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(op.caller_append.is_none(), "{source}\n{op:?}");
            }
        }
    }
}
