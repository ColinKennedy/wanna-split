//! wanna-split leaves a short function alone, whatever its lines look like. Examples in
//! tests are short, so give them more to do before asking about their ranges.
use wanna_split::splits::planner::{self, Finding, Operation};

/// Enough lines for a function that is not short.
const LINES: usize = 24;

fn move_up(op: &mut Operation, lines: usize) {
    op.start -= lines;
    op.end -= lines;
    op.children
        .iter_mut()
        .for_each(|child| move_up(child, lines));
}

/// Analyze one function as if it started with a few calls. The findings have the
/// line numbers of `source`.
pub fn analyze_longer(source: &str, maximum: usize) -> Vec<Finding> {
    let extra = LINES.saturating_sub(source.lines().count());
    let (signature, body) = source.split_once('\n').unwrap();
    let calls = "    prepare()\n".repeat(extra);
    let longer = format!("{signature}\n{calls}{body}");
    let mut findings = planner::analyze(&longer, maximum).unwrap();
    findings
        .iter_mut()
        .flat_map(|finding| &mut finding.plans)
        .flatten()
        .for_each(|op| move_up(op, extra));
    findings
}
