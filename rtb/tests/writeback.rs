//! Keep a write with its temporary receiver state and the original restoration.
use read_that_back::splits::planner::analyze;

const PUBLISH: &str = "def publish(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)
";

#[test]
fn the_caller_updates_the_record_and_one_helper_publishes_it() {
    for (source, range) in [
        (PUBLISH.to_owned(), (3, 8)),
        (PUBLISH.replace("    renderer.prepare(book)\n", ""), (3, 7)),
        // Even a call on the same renderer can concern a different operation.
        (
            PUBLISH.replace("renderer.prepare(book)", "renderer.audit(values)"),
            (4, 8),
        ),
    ] {
        let findings = analyze(&source, 1).unwrap();
        let [finding] = findings.as_slice() else {
            panic!("expected a writeback in {source}");
        };
        let [op] = finding.plans[0].as_slice() else {
            panic!("{finding:?}");
        };
        assert_eq!((op.start, op.end), range, "{op:?}\n{source}");
        assert_eq!(op.inputs, ["book", "renderer", "values"]);
        assert_eq!(op.hidden, ["previous", "sheet"]);
        assert!(op.outputs.is_empty() && !op.checks && op.appends_to.is_none());
    }
}

fn no_writeback(source: &str) {
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(!op.outputs.is_empty() || op.checks, "{op:?}\n{source}");
        }
    }
}

#[test]
fn restore_the_saved_value_on_the_same_receiver_with_the_same_method() {
    for source in [
        PUBLISH.replace("previous = sheet.is_live()", "previous = book.is_live()"),
        PUBLISH.replace("sheet.set_live(False)", "book.set_live(False)"),
        PUBLISH.replace("sheet.set_live(previous)", "book.set_live(previous)"),
        PUBLISH.replace("sheet.set_live(previous)", "sheet.set_visible(previous)"),
        PUBLISH.replace("sheet.set_live(previous)", "sheet.set_live(not previous)"),
        PUBLISH.replace("sheet.set_live(previous)", "sheet.set_live(True)"),
        format!("{PUBLISH}    return previous\n"),
    ] {
        no_writeback(&source);
    }
}

#[test]
fn setup_and_restoration_cannot_stand_in_for_a_write_or_absorb_other_effects() {
    for source in [
        PUBLISH.replace("    sheet.write(serialize(values))\n", ""),
        PUBLISH.replace("sheet.write(serialize(values))", "sheet.refresh()"),
        PUBLISH.replace("sheet.write(serialize(values))", "sheet.write('')"),
        PUBLISH.replace("sheet.write(", "book.write("),
        PUBLISH.replace("sheet.write(", "audit(values)\n    sheet.write("),
        PUBLISH.replace("    values['total'] = total\n", ""),
    ] {
        no_writeback(&source);
    }
}
