//! Keep repeated measurements in place without using them to justify a split.
use wanna_split::splits::planner::{analyze, render, Style};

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
