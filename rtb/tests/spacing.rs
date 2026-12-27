//! Keep repeated measurements in place without using them to justify a split.
use read_that_back::splits::planner::{analyze, render, Style};

// Reduced draw method, keeping the spacing paragraph at its original lines.
fn draw() -> String {
    "\n".repeat(151)
        + "class Style:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == len(blocks)

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines
"
}

#[test]
fn keeps_the_entire_spacing_loop_with_its_accumulator() {
    let findings = analyze(&draw(), 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (156, 169));
    assert_eq!(op.outputs, ["lines"]);
    assert!(op.hidden.iter().any(|n| n == "blocks_len"));
    assert!(op.forwarded.is_empty());
    assert_eq!(op.repeated_call.as_deref(), Some("len(blocks)"));
    for style in [
        Style::Ranges,
        Style::Review,
        Style::Deep,
        Style::Caller,
        Style::Outline,
    ] {
        let text = render(&findings, style);
        assert!(text.contains("unused len(blocks) assignment exactly once BEFORE the loop"));
        assert!(text.contains("even when the collection is empty"));
        assert!(text.contains("second len(blocks) call at its original position inside the loop"));
        assert!(text.contains("original iteration and append operations"));
    }
}

fn rejects_spacing(source: &str) {
    let start = source
        .lines()
        .position(|s| s.trim() == "lines = []")
        .unwrap()
        + 1;
    let findings = analyze(source, 10).unwrap();
    for op in findings.iter().flat_map(|f| f.plans.iter().flatten()) {
        assert!(op.start > start || op.end < start + 2, "{op:?}\n{source}");
    }
}

#[test]
fn unrelated_or_effectful_calls_do_not_connect_statements() {
    for source in [
        format!("from lib import len\n{}", draw()),
        format!("enumerate = observe\n{}", draw()),
        draw().replacen("len(blocks)", "len(info)", 1),
        draw().replacen("len(blocks)", "notify(blocks)", 1),
        draw().replace("len(blocks)", "next(blocks)"),
        draw().replace("len(blocks)", "blocks.pop()"),
        draw().replace("len(blocks)", "len(blocks, flag=True)"),
        draw().replace("len(blocks)", "len(load(blocks))"),
        draw().replace("cls, info", "cls, info, len"),
        draw().replace("cls, info", "cls, info, enumerate"),
        draw().replace(
            "blocks = collect(info)",
            "from lib import len\n        blocks = collect(info)",
        ),
        draw().replace(
            "blocks = collect(info)",
            "len = notify\n        blocks = collect(info)",
        ),
        draw().replace("enumerate(blocks)", "enumerate(info)"),
        draw().replace("lines.extend(block_lines)", "blocks.append(block_lines)"),
        draw().replace("lines.extend(block_lines)", "mutate(blocks)"),
        draw().replace("lines.extend(block_lines)", "audit(block_lines)"),
        draw().replace(
            "is_last_block = index + 1 == len(blocks)",
            "len(blocks)\n            is_last_block = index == 1",
        ),
        draw().replace("if is_last_block:", "if index == 1:"),
        draw().replace("continue", "pass"),
    ] {
        rejects_spacing(&source);
    }
}

#[test]
fn an_unused_measurement_neither_forwards_a_parameter_nor_meets_the_local_threshold() {
    let source = "def join(rows):
    result = []
    count = len(rows)
    for row in rows:
        if len(rows) > 1:
            result.append(row)
    return emit(result)
";
    assert!(analyze(source, 1).unwrap().is_empty());
    let source = source.replace(
        "result.append(row)",
        "value = pack(row)\n            result.append(value)",
    );
    let findings = analyze(&source, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 7));
    assert!(op.forwarded.is_empty());
}
