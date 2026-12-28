//! Evidence that multiple outputs belong to one operation.
use super::{
    assignment, inputs, mutation::has_write, sections::append_receiver, Block, Dataflow, Split,
    Statement, Syntax, Uses,
};
use crate::dataflow::has_assignment;
use ruff_python_ast::{
    comparable::ComparableStmt, CmpOp, ExceptHandler, Expr, ExprCall, Operator, Stmt, StmtIf,
};
use ruff_text_size::Ranged;
use std::collections::HashSet;

pub(super) fn top_level<'a>(body: &'a [Stmt], split: &Split) -> Option<(&'a [Stmt], &'a [Stmt])> {
    let rest = &body[body.partition_point(|s| s.end() <= split.range.start())..];
    let (inside, after) = rest.split_at(rest.partition_point(|s| s.end() <= split.range.end()));
    (inside.first()?.start() == split.range.start() && inside.last()?.end() == split.range.end())
        .then_some((inside, after))
}

pub(super) fn reads(expr: &Expr, name: &str) -> bool {
    inputs(expr).any(|n| n == name)
}

/// Each arm makes exactly one assignment to the same binding.
pub(super) fn chosen_name(choice: &StmtIf) -> Option<&str> {
    let ([first], [other]) = (choice.body.as_slice(), choice.elif_else_clauses.as_slice()) else {
        return None;
    };
    let [second] = other.body.as_slice() else {
        return None;
    };
    let name = assignment(first)?.0;
    (other.test.is_none() && assignment(second)?.0 == name).then_some(name)
}

/// An if/else can hide one implementation detail when its private choice
/// feeds a calculation shared by separate statements in the caller. Stop
/// counting uses when the binding changes, even if the spelling survives.
pub(super) fn shared_calculation(
    syntax: &Syntax,
    flow: &Dataflow,
    block: &Block,
    statements: &[&Statement],
    split: &Split,
    hidden: &[String],
) -> bool {
    let ([choice, finish], [local], [result]) = (statements, hidden, split.outputs.as_slice())
    else {
        return false;
    };
    if split.moved != hidden
        || !split.updated.is_empty()
        || !(1..=2).contains(&split.inputs.len())
        || syntax.choices.get(&choice.range).copied() != Some(local.as_str())
        || syntax.assignments.get(&finish.range).copied() != Some(result.as_str())
        || syntax.forwarding.contains(&finish.range)
    {
        return false;
    }
    let Some(id) = flow.names.iter().position(|n| n == result) else {
        return false;
    };
    block
        .statements
        .iter()
        .skip_while(|st| st.range.start() < split.range.end())
        .map(|st| Uses::new(flow, st))
        .take_while(|u| {
            !u.written.contains(id) && !u.changed.contains(id) && !u.deleted.contains(id)
        })
        .filter(|u| u.touched.contains(id))
        .nth(1)
        .is_some()
}

fn call(stmt: &Stmt) -> Option<&ExprCall> {
    stmt.as_expr_stmt()?.value.as_call_expr()
}

/// Two assignments can finish a loop's work. Each result must consume
/// a different accumulator from that loop. The ordinary shared-producer
/// check has already established that the results belong together.
pub(super) fn finishes_pair(
    syntax: &Syntax,
    split: &Split,
    statements: &[&Statement],
    uses: &[Uses],
) -> bool {
    let ([.., step, first, last], [.., updates, a, b]) = (statements, uses) else {
        return false;
    };
    if split.outputs.len() != 2 || !syntax.loop_bodies.contains_key(&step.range) {
        return false;
    }
    let targets = [first, last].map(|s| syntax.assignments.get(&s.range).copied());
    if !split
        .outputs
        .iter()
        .all(|s| targets.contains(&Some(s.as_str())))
    {
        return false;
    }
    let left = updates.changed.and(&a.touched);
    let right = updates.changed.and(&b.touched);
    !left.is_empty() && !right.is_empty() && left.and(&right).is_empty()
}

/// A retry creates a candidate and derives the second result from it.
/// The final call uses both the winning candidate and a private option
/// that also governed the attempt. An unrelated trailing call stays out.
pub(super) fn finishes_retry(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    if split.outputs.len() != 2 || !split.updated.is_empty() {
        return false;
    }
    let Some(([.., Stmt::While(retry), Stmt::If(finish)], _)) = top_level(body, split) else {
        return false;
    };
    let ([create, Stmt::Try(attempt)], [action]) = (retry.body.as_slice(), finish.body.as_slice())
    else {
        return false;
    };
    let ([acquire, Stmt::Break(_)], [ExceptHandler::ExceptHandler(handler)]) =
        (attempt.body.as_slice(), attempt.handlers.as_slice())
    else {
        return false;
    };
    let (Some((candidate, Expr::Call(_))), Some((result, Expr::Call(open))), Some(finalize)) =
        (assignment(create), assignment(acquire), call(action))
    else {
        return false;
    };
    let [Expr::Name(winner), Expr::Name(option)] = finalize.arguments.args.as_ref() else {
        return false;
    };
    let retries = match handler.body.as_slice() {
        [Stmt::Continue(_)] => true,
        [Stmt::If(check), Stmt::Raise(_)] => {
            check.elif_else_clauses.is_empty()
                && matches!(check.body.as_slice(), [Stmt::Continue(_)])
        }
        _ => false,
    };
    retries
        && matches!(retry.test.as_ref(), Expr::BooleanLiteral(b) if b.value)
        && retry.orelse.is_empty()
        && attempt.orelse.is_empty()
        && attempt.finalbody.is_empty()
        && !attempt.is_star
        && split.outputs.iter().all(|n| n == candidate || n == result)
        && open
            .arguments
            .args
            .iter()
            .any(|arg| matches!(arg, Expr::Name(n) if n.id == candidate))
        && open
            .arguments
            .args
            .iter()
            .any(|arg| reads(arg, option.id.as_str()))
        && finish.elif_else_clauses.is_empty()
        && hidden.iter().any(|n| n == option.id.as_str())
        && reads(&finish.test, option.id.as_str())
        && !has_assignment(&finish.test)
        && winner.id == candidate
        && finalize.arguments.keywords.is_empty()
}

/// A field converts its own value or receives a default when absent.
/// A test of one field cannot justify replacing a different field.
fn normalized_field(stmt: &Stmt) -> Option<&str> {
    let (guard, update) = if let Stmt::If(branch) = stmt {
        let [update] = branch.body.as_slice() else {
            return None;
        };
        let test = branch.test.as_compare_expr()?;
        if !branch.elif_else_clauses.is_empty()
            || !matches!(test.comparators.as_ref(), [Expr::NoneLiteral(_)])
            || !matches!(test.ops.as_ref(), [CmpOp::Is | CmpOp::IsNot])
        {
            return None;
        }
        (Some(test), update)
    } else {
        (None, stmt)
    };
    let (field, value) = assignment(update)?;
    if let Some(test) = guard {
        if test.left.as_name_expr()?.id != field {
            return None;
        }
        if test.ops.as_ref() == [CmpOp::Is] {
            let default = match value {
                Expr::List(l) => l.elts.is_empty(),
                Expr::Dict(d) => d.items.is_empty(),
                Expr::Tuple(t) => t.elts.is_empty(),
                _ => value.is_literal_expr(),
            };
            return default.then_some(field);
        }
    }
    let convert = value.as_call_expr()?;
    (convert.func.is_name_expr()
        && convert.arguments.keywords.is_empty()
        && matches!(convert.arguments.args.as_ref(), [Expr::Name(n)] if n.id == field))
    .then_some(field)
}

/// Treat a branch as a producer only if every successful path does one
/// thing: assign the record from the same input. Whole-statement dataflow
/// alone would also accept unrelated effects inside an arm.
fn selects_record(producers: &[Stmt], input: &str, record: &str) -> bool {
    let count = producers
        .iter()
        .take_while(|s| assignment(s).is_some())
        .count();
    let (setup, [Stmt::If(choice), padding @ ..]) = producers.split_at(count) else {
        return false;
    };
    if choice
        .elif_else_clauses
        .last()
        .is_none_or(|c| c.test.is_some())
        || setup
            .iter()
            .any(|s| assignment(s).is_some_and(|(_, value)| has_assignment(value)))
        || !padding.iter().all(|s| {
            assignment(s).is_some_and(|(name, value)| {
                name == record && reads(value, record) && !has_assignment(value)
            })
        })
    {
        return false;
    }
    let mut paths = 0;
    let first = (Some(choice.test.as_ref()), &choice.body);
    let rest = choice
        .elif_else_clauses
        .iter()
        .map(|c| (c.test.as_ref(), &c.body));
    for (test, body) in std::iter::once(first).chain(rest) {
        if test.is_some_and(has_assignment) {
            return false;
        }
        match body.as_slice() {
            [Stmt::Raise(_)] => {}
            [step]
                if assignment(step).is_some_and(|(name, value)| {
                    name == record && reads(value, input) && !has_assignment(value)
                }) =>
            {
                paths += 1
            }
            _ => return false,
        }
    }
    paths >= 2
}

/// One privately selected record is unpacked once. The caller immediately
/// branches on its discriminator. Every other field is normalized exactly
/// once and none of the producer's temporary names escape.
pub(super) fn normalized_fields(
    body: &[Stmt],
    split: &Split,
    hidden: &[String],
) -> Option<Vec<String>> {
    if split.inputs.len() != 1
        || !split.updated.is_empty()
        || hidden != split.moved
        || hidden.len() < 2
    {
        return None;
    }
    let (inside, [Stmt::If(decision), ..]) = top_level(body, split)? else {
        return None;
    };
    let (prefix, updates) = inside.split_at(inside.len().checked_sub(split.outputs.len() - 1)?);
    let [producers @ .., Stmt::Assign(unpack)] = prefix else {
        return None;
    };
    let [Expr::Tuple(fields)] = unpack.targets.as_slice() else {
        return None;
    };
    let source = unpack.value.as_name_expr()?.id.as_str();
    if !hidden.iter().any(|n| n == source)
        || !selects_record(producers, &split.inputs[0], source)
        || fields.elts.len() != split.outputs.len()
    {
        return None;
    }
    let mut ordered = Vec::new();
    let mut remaining = HashSet::new();
    for field in &fields.elts {
        let name = field.as_name_expr()?.id.as_str();
        if !split.outputs.iter().any(|n| n == name) || !remaining.insert(name) {
            return None;
        }
        ordered.push(name.to_owned());
    }
    for update in updates {
        if !remaining.remove(normalized_field(update)?) {
            return None;
        }
    }
    let key = remaining.into_iter().next()?;
    reads(&decision.test, key).then_some(ordered)
}

/// A receiver method that takes the pending count as its only argument.
fn cursor<'a>(action: &'a ExprCall, count: &str) -> Option<&'a str> {
    let [Expr::Name(arg)] = action.arguments.args.as_ref() else {
        return None;
    };
    let owner = action.func.as_attribute_expr()?.value.as_name_expr()?;
    (arg.id == count && action.arguments.keywords.is_empty()).then_some(owner.id.as_str())
}

fn appended<'a>(step: &'a Stmt, list: &str) -> Option<&'a Expr> {
    let action = call(step)?;
    (append_receiver(action)?.id == list).then_some(&action.arguments.args[0])
}

/// The loop and tail both append a run, advance by exactly that count
/// and restore the counter. Extra items may follow a run inside the loop.
fn repeated_flush(
    branch: &StmtIf,
    tail: &StmtIf,
    zero: &Stmt,
    items: &str,
    count: &str,
    receiver: &str,
) -> Option<()> {
    let [emit, advance, reset] = tail.body.as_slice() else {
        return None;
    };
    let (prefix, extra) = branch.body.split_at_checked(tail.body.len())?;
    if !tail.elif_else_clauses.is_empty()
        || tail.test.as_name_expr()?.id != count
        || cursor(appended(emit, items)?.as_call_expr()?, count)? != receiver
        || cursor(call(advance)?, count)? != receiver
        || ComparableStmt::from(reset) != ComparableStmt::from(zero)
        || !prefix
            .iter()
            .map(ComparableStmt::from)
            .eq(tail.body.iter().map(ComparableStmt::from))
    {
        return None;
    }
    for step in extra {
        if has_write(appended(step, items)?) {
            return None;
        }
    }
    Some(())
}

/// Return the last observation too, so the caller can diagnose an empty
/// collection without another read from the stateful receiver.
pub(super) fn flushed_cursor(body: &[Stmt], split: &Split, hidden: &[String]) -> Option<String> {
    let [count] = hidden else { return None };
    if split.outputs.len() != 2 || split.moved != hidden {
        return None;
    }
    let ([init, zero, read, Stmt::While(scan), Stmt::If(tail)], [Stmt::If(check), ..]) =
        top_level(body, split)?
    else {
        return None;
    };
    let (items, list) = assignment(init)?;
    let (offset, start) = assignment(zero)?;
    let (observed, probe) = assignment(read)?;
    let receiver = cursor(probe.as_call_expr()?, count)?;
    if !list.as_list_expr()?.elts.is_empty()
        || offset != count
        || *start.as_number_literal_expr()?.value.as_int()? != 0
        || !split.outputs.iter().all(|n| n == items || n == observed)
        || !split.inputs.iter().any(|n| n == receiver)
        || split.updated.iter().any(|n| n != receiver)
    {
        return None;
    }

    let [Stmt::If(branch), next] = scan.body.as_slice() else {
        return None;
    };
    let [otherwise] = branch.elif_else_clauses.as_slice() else {
        return None;
    };
    let [Stmt::AugAssign(increment)] = otherwise.body.as_slice() else {
        return None;
    };
    if !scan.orelse.is_empty()
        || !reads(&scan.test, observed)
        || !reads(&branch.test, observed)
        || has_write(&scan.test)
        || has_write(&branch.test)
        || ComparableStmt::from(read) != ComparableStmt::from(next)
        || otherwise.test.is_some()
        || increment.target.as_name_expr()?.id.as_str() != count
        || increment.op != Operator::Add
        || *increment.value.as_number_literal_expr()?.value.as_int()? != 1
    {
        return None;
    }
    repeated_flush(branch, tail, zero, items, count, receiver)?;
    let [Stmt::Raise(error)] = check.body.as_slice() else {
        return None;
    };
    (reads(&check.test, items) && reads(error.exc.as_deref()?, observed))
        .then(|| receiver.to_owned())
}
