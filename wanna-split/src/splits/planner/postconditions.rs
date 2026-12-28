//! Keep required checks with a scan that already earns its own helper.
use super::{
    assignment, inputs, mutation::writes, scope::ScopeBarriers, sibling_split, whole_lines, Block,
    Candidate, Returns, Subject, Syntax, Uses,
};
use ruff_python_ast::{helpers::any_over_body, Expr, Stmt, StmtIf, UnaryOp};
use ruff_text_size::Ranged;

/// An optional diagnostic must report the same private message as the error.
fn failure(guard: &StmtIf, syntax: &Syntax) -> Option<()> {
    let [setup @ .., Stmt::Raise(error)] = guard.body.as_slice() else {
        return None;
    };
    if setup.is_empty() {
        return Some(());
    }
    let (message, _) = assignment(&setup[0])?;
    if !syntax.confined(message, guard.range())
        || !inputs(error.exc.as_ref()?).any(|n| n == message)
    {
        return None;
    }
    if let [_, report] = setup {
        let call = report.as_expr_stmt()?.value.as_call_expr()?;
        let method = call.func.as_attribute_expr()?;
        if !method.value.is_name_expr()
            || !matches!(
                method.attr.as_str(),
                "debug" | "info" | "warning" | "error" | "critical"
            )
            || !matches!(call.arguments.args.as_ref(), [Expr::Name(arg)] if arg.id == message)
            || !call.arguments.keywords.is_empty()
        {
            return None;
        }
    }
    (setup.len() <= 2).then_some(())
}

/// The condition tests a single value. A policy involving another name,
/// an alternate branch or a partial exit belongs to the caller.
fn checked<'a>(stmt: &'a Stmt, syntax: &Syntax, barriers: &ScopeBarriers) -> Option<&'a str> {
    let guard = stmt.as_if_stmt()?;
    if !guard.elif_else_clauses.is_empty() {
        return None;
    }
    failure(guard, syntax)?;
    let value = match guard.test.as_ref() {
        Expr::UnaryOp(test) if test.op == UnaryOp::Not => test.operand.as_ref(),
        Expr::Compare(test) if matches!(test.comparators.as_ref(), [limit] if limit.is_literal_expr()) => {
            test.left.as_ref()
        }
        value => value,
    };
    match value {
        Expr::Name(n) => Some(n.id.as_str()),
        Expr::Call(call)
            if barriers.builtin(&call.func, "len") && call.arguments.keywords.is_empty() =>
        {
            let [Expr::Name(n)] = call.arguments.args.as_ref() else {
                return None;
            };
            Some(n.id.as_str())
        }
        _ => None,
    }
}

/// A fallback can validate a fact derived from the scan and use the
/// checked collection to finish the lookup. Every assignment must feed
/// the next check or the single result at the end of this suite.
fn continuation<'a>(
    source: &'a str,
    rest: &'a [Stmt],
    syntax: &Syntax,
    barriers: &ScopeBarriers,
) -> Option<&'a str> {
    let mut current = source;
    let mut validated = false;
    for stmt in rest {
        if let Some((target, value)) = assignment(stmt) {
            if target == source || !inputs(value).any(|n| n == current) {
                return None;
            }
            current = target;
        } else {
            if current == source || checked(stmt, syntax, barriers)? != current {
                return None;
            }
            validated = true;
            current = source;
        }
    }
    (validated && current != source).then_some(current)
}

pub(super) fn finish(
    prior: &Candidate,
    syntax: &Syntax,
    barriers: &ScopeBarriers,
    subject: &Subject,
    block: &Block,
    newlines: &[usize],
) -> Option<Candidate> {
    let tail = *syntax.after_scan.get(&prior.range.end())?;
    let name = checked(tail.first()?, syntax, barriers)?;
    let op = &prior.op;
    // Do not peel one failure off a series of checks in the caller.
    if matches!(tail.get(1), Some(Stmt::If(next)) if next.body.last().is_some_and(Stmt::is_raise_stmt))
        || !op.mutates.is_empty()
        || op.appends_to.is_some()
        || op.inputs.iter().any(|s| s == name)
    {
        return None;
    }
    let start = block
        .statements
        .partition_point(|stmt| stmt.range.end() <= prior.range.start());
    let scan = block.statements.get(start + prior.size - 1)?;
    let usage = Uses::new(subject.flow, scan);
    let tested = subject.flow.names.iter().position(|n| n == name)?;
    if !usage.written.contains(tested) && !usage.changed.contains(tested) {
        return None;
    }
    let (extra, result) = match op.outputs.as_slice() {
        [a, b] if a == name || b == name => {
            (&tail[..1], if a == name { b.as_str() } else { a.as_str() })
        }
        [value] if value == name => {
            // A search assigns its result. An empty collection by itself
            // can still be a valid result for the caller to decide about.
            if usage.written.contains(tested) {
                (&tail[..1], name)
            } else {
                (tail, continuation(name, &tail[1..], syntax, barriers)?)
            }
        }
        _ => return None,
    };
    let size = prior.size + extra.len();
    let range = prior.range.cover(extra.last()?.range());
    let run = block.statements.get(start..start + size)?;
    let split = sibling_split(subject, run, range)?;
    if split.inputs != op.inputs
        || split.outputs != [result]
        || !split.updated.is_empty()
        || !split.unset.is_empty()
        || split.returns != Returns::Never
        || split.awaits
        || barriers.excludes(&split)
        || any_over_body(extra, writes)
        || syntax
            .recursive
            .iter()
            .any(|call| range.contains_range(*call))
        || (name != result && !syntax.confined(name, range))
    {
        return None;
    }
    let mut op = op.clone();
    op.end = whole_lines(subject.source, range, newlines)?.1;
    op.hidden = syntax.hidden(subject.flow, &split);
    op.outputs = split.outputs;
    Some(Candidate {
        is_known: true,
        range,
        op,
        size,
        value: prior.value,
        substantive: prior.substantive,
    })
}
