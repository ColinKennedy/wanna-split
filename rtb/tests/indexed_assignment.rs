//! A helper may compute the replacement while the caller owns the indexed store.
use read_that_back::splits::planner::{analyze, Operation};

const REPLACE: &str = r#"def update_rows(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(rendered)
"#;

fn assignments(source: &str) -> Vec<Operation> {
    analyze(source, 3)
        .unwrap()
        .into_iter()
        .flat_map(|f| f.plans.into_iter().flatten())
        .filter(|op| op.assignment.is_some())
        .collect()
}

#[test]
fn final_expression_moves_but_the_indexed_store_stays_in_the_loop() {
    let candidates = analyze(REPLACE, 1).unwrap();
    let [op] = candidates[0].plans[0].as_slice() else {
        panic!("{candidates:?}")
    };
    assert_eq!((op.start, op.end), (5, 12));
    assert_eq!(op.inputs, ["formatter", "palette", "row", "width"]);
    assert!(op.hidden.iter().any(|n| n == "rendered"));
    assert!(op.outputs.is_empty() && op.mutates.is_empty());
    let write = op.assignment.as_ref().unwrap();
    assert_eq!(write.target, "table[position]");
    assert_eq!(write.value, r#"formatter("").join(rendered)"#);
}

#[test]
fn the_store_must_be_a_complete_and_independent_last_step() {
    for source in [
        REPLACE.replace("width - used", "width - used - position"),
        REPLACE.replace("table[position]", "table[choose(position)]"),
        REPLACE.replace("table[position]", "table[other]"),
        REPLACE.replace("table[position]", "table.other"),
        REPLACE.replace("table[position]", "rendered[position]"),
        REPLACE.replace(r#"formatter("").join"#, "palette[width].join"),
        REPLACE
            .replace(r#"formatter("").join"#, "row_factory.join")
            .replace("palette, formatter", "palette, formatter, row_factory"),
        REPLACE.replace("join(rendered)", "join(rendered, position)"),
        REPLACE.replace("join(rendered)", "join(result := rendered)"),
        format!("{REPLACE}        remember(rendered)\n"),
        format!("{REPLACE}    return rendered\n"),
        format!("{REPLACE}    sum = defer\n"),
        format!("sum = defer\n{REPLACE}"),
        REPLACE.replace("measure(piece.size)", "measure(row.size)"),
    ] {
        assert!(assignments(&source).is_empty(), "{source}");
    }
}

#[test]
fn extending_the_range_cannot_move_a_recursive_call() {
    let source = "class Tree:
    def expand(self, rows):
        for index, row in enumerate(rows):
            if not row:
                continue
            parts = row.split()
            size = len(parts)
            children = []
            for part in parts:
                children.append(self.child(part, size))
            rows[index] = self.expand(children)
        return rows
";
    assert!(assignments(source).is_empty());
    assert!(!assignments(&source.replace("self.expand", "self.format")).is_empty());
}
