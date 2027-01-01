//! Print sections own their alternatives, with the breaks between them
//! and any later actions left in the caller.
use wanna_split::splits::planner::{analyze, render, Style};

const INVENTORY: &str = r#"def display(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))
    print("\n")
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()
"#;

#[test]
fn print_the_empty_case_and_rows_together_without_moving_the_separator() {
    for source in [
        INVENTORY.to_owned(),
        INVENTORY.replace("print(\"\\n\")", "print()"),
        INVENTORY.replace("pair[0].title", "pair.title"),
    ] {
        let found = analyze(&source, 3).unwrap();
        let [left, right] = found[0].plans[0].as_slice() else {
            panic!("{found:?}")
        };
        assert_eq!((left.start, left.end), (2, 8));
        assert_eq!(left.inputs, ["rows"]);
        assert_eq!(left.hidden, ["count", "part"]);
        assert_eq!((right.start, right.end), (10, 16));
        assert_eq!(right.inputs, ["alarms", "options"]);
        assert_eq!(right.hidden, ["fmt", "line"]);
        for op in [left, right] {
            assert!(op.print_section && op.mutates.is_empty() && op.outputs.is_empty());
        }
        let review = render(&found, Style::Review);
        assert_eq!(review.matches("Leave separators in the caller").count(), 1);
        assert_eq!(
            review
                .matches("print the empty message or the formatted rows")
                .count(),
            2
        );
    }
}
