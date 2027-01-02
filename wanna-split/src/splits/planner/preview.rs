//! Put the original Python beside a diagnostic without changing the chosen plan.
use super::{render_report, Finding, Operation, Style};
use std::collections::HashSet;
use std::fmt::Write;
use std::path::Path;
use unicode_width::UnicodeWidthStr;

/// One text report can cover many files and several project-specific styles.
pub struct SourcePreview {
    width: usize,
    shown: HashSet<&'static str>,
}

impl SourcePreview {
    #[must_use]
    pub fn new(width: usize) -> Self {
        Self {
            width,
            shown: HashSet::new(),
        }
    }

    /// Use the exact source passed to the planner, including original comments.
    pub fn render(
        &mut self,
        file: &Path,
        source: &str,
        findings: &[Finding],
        style: Style,
    ) -> String {
        let source = Source {
            path: visible(&file.to_string_lossy()),
            lines: source.lines().collect(),
            width: self.width,
        };
        render_report(findings, style, Some(&source), &mut self.shown)
    }
}

pub(super) struct Source<'a> {
    path: String,
    lines: Vec<&'a str>,
    width: usize,
}

impl Source<'_> {
    pub(super) fn write_block(&self, text: &mut String, op: &Operation, message: &str) {
        let header = format!("{}:{}: {}", self.path, op.start, visible(message));
        let Some(lines) = self.lines.get(op.start.saturating_sub(1)..op.end) else {
            // A library caller can provide stale findings. Never invent source.
            writeln!(text, "\n{header}").unwrap();
            return;
        };
        // Show what moves to the helper, without a line that leaves it first.
        let stays = |index: usize| {
            op.reorder
                .as_ref()
                .is_some_and(|reorder| reorder.lines.contains(op.start + index))
        };
        let rows: Vec<_> = lines
            .iter()
            .enumerate()
            .filter(|(index, _)| !stays(*index))
            .map(|(_, line)| expand_tabs(line))
            .collect();
        let indent = rows
            .iter()
            .filter(|line| !line.trim_matches(' ').is_empty())
            .map(|line| line.len() - line.trim_start_matches(' ').len())
            .min()
            .unwrap_or(0);
        let rows = rows.iter().map(|line| &line[indent.min(line.len())..]);
        let widest = rows.clone().map(UnicodeWidthStr::width).max().unwrap_or(0);
        const GAP: usize = 4;
        let column = header.width() + GAP;
        let beside = column + widest <= self.width;
        let padding = " ".repeat(if beside { column } else { GAP });

        // Only the header starts at the left edge, including for nested helpers.
        // A line containing a diagnostic inside a Python string is just source.
        write!(text, "\n{header}").unwrap();
        if !beside {
            text.push('\n');
        }
        for (index, line) in rows.enumerate() {
            if !line.is_empty() {
                if beside && index == 0 {
                    text.push_str(&padding[..GAP]);
                } else {
                    text.push_str(&padding);
                }
                text.push_str(line);
            }
            text.push('\n');
        }
    }
}

/// Expand tabs at the original Python tab stops, before shifting the block.
fn expand_tabs(line: &str) -> String {
    let mut parts = line.split('\t');
    let mut output = visible(parts.next().unwrap_or_default());
    let mut column = output.width();
    for part in parts {
        let spaces = 8 - column % 8;
        let part = visible(part);
        column += spaces + part.width();
        output.extend(std::iter::repeat_n(' ', spaces));
        output.push_str(&part);
    }
    output
}

/// Escape controls from paths, literals and comments, including ANSI sequences.
fn visible(value: &str) -> String {
    let mut result = String::with_capacity(value.len());
    for c in value.chars() {
        if c.is_control() || matches!(c, '\u{2028}'..='\u{202e}' | '\u{2066}'..='\u{2069}') {
            result.extend(c.escape_default());
        } else {
            result.push(c);
        }
    }
    result
}

#[cfg(test)]
mod tests {
    use super::*;

    fn finding(name: &str, start: usize, end: usize) -> Finding {
        Finding {
            function: name.into(),
            plans: vec![vec![Operation {
                start,
                end,
                inputs: vec!["items".into()],
                outputs: vec!["total".into()],
                ..Operation::default()
            }]],
        }
    }

    #[test]
    fn renders_the_complete_report_across_files_and_layouts() {
        let mut preview = SourcePreview::new(84);
        let mut source = "def cost(items):\r\n    total = 0\r\n    for item in items:\r\n        # Apply fees.\r\n\r\n".to_owned();
        for i in 1..=16 {
            writeln!(source, "        total += fee{i}(item)").unwrap();
        }
        source.push_str("    return total");
        let first = preview.render(
            Path::new("a.py"),
            &source,
            &[finding("cost", 2, 21)],
            Style::Ranges,
        );
        let second = preview.render(
            Path::new(r"C:\long directory with spaces\charges.py"),
            "def charges(items):\n    total = sum(items)",
            &[finding("charges", 2, 2)],
            Style::Ranges,
        );
        // The CLI separates reports by one blank line and adds a final newline.
        let expected = concat!(
            "wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.\n\n",
            "cost · Plan 1 of 1\n\n",
            "a.py:2: WS201 Lines 2-21: (items) -> total    total = 0\n",
            "                                              for item in items:\n",
            "                                                  # Apply fees.\n\n",
        );
        let fees: String = (1..=16)
            .map(|i| {
                format!("                                                  total += fee{i}(item)\n")
            })
            .collect();
        assert_eq!(
            format!("{first}\n{second}\n"),
            format!("{expected}{fees}\ncharges · Plan 1 of 1\n\nC:\\long directory with spaces\\charges.py:2: WS201 Lines 2-2: (items) -> total\n    total = sum(items)\n\n")
        );
    }

    #[test]
    fn width_is_in_display_cells_and_includes_the_widest_continuation() {
        let source = "def cost(items):\r\n\ttotal = '''e\u{301}\r\n\t\t界界界界界界界\r\n\t'''";
        let path = Path::new("界.py");
        let header = "界.py:2: WS201 Lines 2-4: (items) -> total";
        let column = header.width() + 4;
        let width = column + 8 + 7 * 2;
        let report = |width| {
            SourcePreview::new(width).render(path, source, &[finding("cost", 2, 4)], Style::Ranges)
        };
        let aligned = report(width);
        let lines: Vec<_> = aligned.lines().rev().take(3).collect();
        assert_eq!(lines[2], format!("{header}    total = '''e\u{301}"));
        assert_eq!(
            lines[1],
            format!("{}界界界界界界界", " ".repeat(column + 8))
        );
        assert_eq!(lines[0], format!("{}'''", " ".repeat(column)));
        assert!(report(width - 1).ends_with(&format!(
            "{header}\n    total = '''e\u{301}\n            界界界界界界界\n    '''\n"
        )));
        assert_eq!(expand_tabs("界\tX\tY"), "界      X       Y");
    }

    #[test]
    fn controls_cannot_change_the_terminal_or_forge_a_finding() {
        let source = "    total = sum(items) # \x1b[2J\u{202e}abc\u{2028}other.py:1: WS201\n    # other.py:1: WS201";
        let report = SourcePreview::new(60).render(
            Path::new("a\nb.py"),
            source,
            &[finding("cost", 1, 2)],
            Style::Ranges,
        );
        assert!(report.ends_with(concat!(
            "a\\nb.py:1: WS201 Lines 1-2: (items) -> total\n",
            "    total = sum(items) # \\u{1b}[2J\\u{202e}abc\\u{2028}other.py:1: WS201\n",
            "    # other.py:1: WS201\n"
        )));
    }
}
