//! A classifier reports rejects to the caller and returns the accepted records.
use read_that_back::splits::planner::{analyze, render, Style};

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

fn no_partition(source: &str) {
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.appends_to.is_none(), "{op:?}\n{source}");
        }
    }
}

#[test]
fn a_skip_can_filter_the_decoded_record_without_a_set() {
    let source = IMPORT
        .replace("    known = set()\n", "")
        .replace("record.key in known", "record.is_expired()")
        .replace("        known.add(record.key)\n", "");
    let findings = analyze(&source, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (4, 17));
    assert_eq!(op.appends_to.as_deref(), Some("skipped"));
    assert_eq!(op.outputs, ["readings"]);
}

#[test]
fn both_paths_must_process_the_current_item_and_only_update_their_own_collections() {
    for source in [
        IMPORT.replace("supported(scan)", "enabled(station)"),
        IMPORT.replace("Problem(scan)", "Problem(station)"),
        IMPORT.replace("            continue\n        record", "        record"),
        IMPORT.replace("decode(scan, units)", "decode(station, units)"),
        IMPORT.replace("(record, reading)", "(station, units)"),
        IMPORT.replace("known.add(record.key)", "known.add(station)"),
        IMPORT.replace("known = set()", "known = station.seen"),
        IMPORT.replace("scans, station):", "scans, station, set):"),
        IMPORT.replace(
            "units = metric_units()",
            "audit(station)\n        units = metric_units()",
        ),
        IMPORT.replace(
            "record = decode",
            "unused = report(scan)\n        record = decode",
        ),
        IMPORT.replace("skipped = []", "skipped = station.errors"),
        IMPORT.replace("readings = []", "readings = station.readings"),
        IMPORT.replace("convert(record, station)", "convert(record, skipped)"),
        IMPORT.replace(
            "known.add(record.key)",
            "known.add(record.key)\n        audit(scan)",
        ),
    ] {
        no_partition(&source);
    }
}

#[test]
fn an_empty_list_and_repacking_the_results_are_not_a_calling_workflow() {
    no_partition(&IMPORT.replace("    station = station or choose_station()\n", ""));
    let (head, _) = IMPORT.split_once("    rows = summarize").unwrap();
    no_partition(&format!("{head}    return readings, skipped\n"));
}
