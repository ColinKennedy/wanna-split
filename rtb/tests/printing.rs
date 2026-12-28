//! Print sections own their alternatives, with the breaks between them
//! and any later actions left in the caller.
use read_that_back::splits::planner::{analyze, render, Style};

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

#[test]
fn reused_local_spellings_are_private_when_each_populated_branch_rebinds_them() {
    let source = INVENTORY.replace(
        "    finish()",
        "    print()\n    if not waits:\n        print('Ready')\n    else:\n        print('Waiting')\n        fmt = '{0.title}' if options.details else '{}'\n        for line in waits:\n            print(fmt.format(line))\n    finish()",
    ).replace("alarms, options", "alarms, options, waits");
    let found = analyze(&source, 1).unwrap();
    let [_, second, last] = found[0].plans[0].as_slice() else {
        panic!("{found:?}")
    };
    assert_eq!((last.start, last.end), (18, 24));
    assert_eq!(last.inputs, ["waits", "options"]);
    assert!(second.hidden.is_empty() && last.hidden.is_empty());
}

#[test]
fn skip_single_sections_and_sections_with_extra_effects_or_shared_state() {
    for source in [
        INVENTORY
            .split_once("    print(\"\\n\")")
            .unwrap()
            .0
            .to_owned(),
        INVENTORY.replace("print(\"\\n\")", "separator()"),
        INVENTORY.replace("if alarms:", "if options.details:"),
        INVENTORY.replace("if alarms:", "if alarms and options.details:"),
        INVENTORY.replace("print(line)", "store(line)"),
        INVENTORY.replace("print(line)", "print(line, file=output)"),
        INVENTORY.replace("print(line)", "print(line); record(line)"),
        INVENTORY.replace("print(line)", "if line:\n                print(line)"),
        INVENTORY.replace("print(\"All clear\")", "return"),
        INVENTORY.replace("a.time()", "a.pop()"),
        INVENTORY.replace("a.time()", "options.time()"),
        INVENTORY.replace("describe(a)", "options.record(a)"),
        INVENTORY.replace("describe(a)", "alarms.consume(a)"),
        INVENTORY.replace("describe(a)", "process(a) if a else None"),
        INVENTORY.replace("fmt", "options"),
        INVENTORY.replace("for a in alarms", "for a in alarms if a.live"),
        INVENTORY.replace("for a in alarms", "for a in rows"),
        INVENTORY.replace("finish()", "finish(fmt)"),
        INVENTORY.replace("finish()", "finish(part)"),
        INVENTORY.replace("finish()", "finish(line)"),
        INVENTORY.replace("finish()", "finish(lambda: count)"),
        INVENTORY.replace("    if not rows:", "    inspect(part)\n    if not rows:"),
        INVENTORY.replace("options.details", "options.details()"),
        INVENTORY.replace("options.details", "(old := options.details)"),
        INVENTORY.replace("pair[0].title", "pair[options.index].title"),
        INVENTORY.replace("pair[0].title", "pair[0].title()"),
        INVENTORY.replace("lambda pair:", "lambda pair=rows:"),
        INVENTORY.replace("options):", "options, print):"),
        format!("print = emit\n{INVENTORY}"),
        format!("sorted = later\n{INVENTORY}"),
    ] {
        let found = analyze(&source, 3).unwrap();
        assert!(
            found
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .all(|op| !op.print_section),
            "{source}\n{found:?}"
        );
    }
}

#[test]
fn two_simple_lists_without_a_format_choice_or_ordering_stay_inline() {
    let source = "def render(first, second):
    if first:
        print('Primary')
        for row in first:
            print('Item {}'.format(row))
    else:
        print('Empty')
    print()
    if second:
        print('Secondary')
        for row in second:
            print('Item {}'.format(row))
    else:
        print('Empty')
";
    assert!(analyze(source, 3).unwrap().is_empty());
}
