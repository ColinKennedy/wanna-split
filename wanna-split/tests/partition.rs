//! A classifier reports rejects to the caller and returns the accepted records.
use wanna_split::splits::planner::{analyze, render, Style};

const IMPORT: &str = "def import_scans(scans, station):
    skipped = []
    station = station or choose_station()
    readings = []
    if METRIC:
        units = metric_units()
    else:
        units = {}
    known = set()
    for scan in scans:
        if not supported(scan):
            skipped.append(Problem(scan))
            continue
        record = decode(scan, units)
        if record.key in known:
            continue
        known.add(record.key)
        reading = convert(record, station)
        readings.append((record, reading))

    rows = summarize(readings)
    return Report(rows=rows, skipped=skipped)
";

#[test]
fn keep_rejection_deduplication_and_conversion_in_one_pass() {
    let findings = analyze(IMPORT, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("{findings:?}");
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}");
    };
    assert_eq!((op.start, op.end), (4, 19));
    assert_eq!(op.inputs, ["scans", "skipped", "station"]);
    assert_eq!(op.appends_to.as_deref(), Some("skipped"));
    assert_eq!(op.outputs, ["readings"]);
    assert_eq!(op.hidden, ["known", "reading", "record", "scan", "units"]);
    assert!(
        render(&findings, Style::Review).contains("append to skipped in place and return readings")
    );
}
