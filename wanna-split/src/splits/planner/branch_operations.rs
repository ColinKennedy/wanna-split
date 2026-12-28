//! Operations within a branch. Move a complete arm or the construction
//! and checks of a single value consumed by the rest of that same suite.
use super::{
    assignment, collection, inputs,
    mutation::stream,
    scans,
    scope::{Ownership, ScopeBarriers},
    terminal_split, whole_lines, Candidate, Operation, Returns, Split, Subject, Syntax, Uses,
};
use crate::dataflow::has_assignment;
use ruff_python_ast::{
    comparable::{ComparableExpr, ComparableKeyword, ComparableStmt},
    helpers::any_over_body,
    CmpOp, ExceptHandler, Expr, ExprCall, Stmt, StmtIf, StmtTry,
};
use ruff_text_size::{Ranged, TextRange};
use std::collections::{HashMap, HashSet};

enum Site<'a> {
    Arm(&'a Expr, &'a [Stmt]),
    Handler(&'a StmtIf),
    Loop(&'a [Stmt]),
    FileEdit(&'a [Stmt]),
    Attempt {
        temporary: &'a str,
        result: &'a str,
        receiver: Option<&'a str>,
    },
    Probes(&'a [Stmt], &'a StmtIf),
}

#[derive(Default)]
pub(super) struct Sites<'a>(HashMap<TextRange, Site<'a>>);

fn arms(choice: &StmtIf) -> impl Iterator<Item = (&Expr, &[Stmt])> {
    let first = (choice.test.as_ref(), choice.body.as_slice());
    let other = choice
        .elif_else_clauses
        .iter()
        .filter_map(|c| Some((c.test.as_ref()?, c.body.as_slice())));
    std::iter::once(first).chain(other)
}

fn actions(choice: &StmtIf) -> impl Iterator<Item = &Stmt> {
    choice
        .body
        .iter()
        .chain(choice.elif_else_clauses.iter().flat_map(|c| &c.body))
}

impl<'a> Sites<'a> {
    pub(super) fn record(&mut self, body: &'a [Stmt]) {
        for (i, stmt) in body.iter().enumerate() {
            match stmt {
                Stmt::If(choice) => {
                    if let [.., first, Stmt::For(_), _, last @ Stmt::For(_)] = &body[..i] {
                        self.0.insert(
                            first.range().cover(last.range()),
                            Site::Probes(&body[i - 4..i], choice),
                        );
                    }
                    for (test, suite) in arms(choice) {
                        if let [.., last @ (Stmt::If(_) | Stmt::Try(_))] = suite {
                            let range = suite[0].range().cover(last.range());
                            self.0.insert(range, Site::Arm(test, suite));
                        } else if let [.., Stmt::For(_), last @ Stmt::Assign(_)] = suite {
                            let range = suite[0].range().cover(last.range());
                            self.0.insert(range, Site::Loop(suite));
                        }
                    }
                }
                Stmt::Try(attempt) => {
                    if let Some([Stmt::If(choice)]) = handler(attempt) {
                        self.0.insert(choice.range(), Site::Handler(choice));
                    }
                    if let [.., setup, flag] = &body[..i] {
                        if let Some(site) = status(setup, flag, attempt) {
                            self.0.insert(setup.range().cover(stmt.range()), site);
                        }
                    }
                }
                Stmt::For(_) if i > 0 && assignment(&body[i - 1]).is_some() => {
                    let pair = &body[i - 1..=i];
                    self.0
                        .insert(pair[0].range().cover(stmt.range()), Site::Loop(pair));
                }
                Stmt::With(_) if i >= 2 && body[i - 2].is_with_stmt() => {
                    let edit = &body[i - 2..=i];
                    self.0
                        .insert(edit[0].range().cover(stmt.range()), Site::FileEdit(edit));
                }
                _ => {}
            }
        }
    }
}

fn only<T>(items: &[T]) -> Option<&T> {
    match items {
        [item] => Some(item),
        _ => None,
    }
}

/// One typed handler, with no exception target whose binding could expire.
fn handler(attempt: &StmtTry) -> Option<&[Stmt]> {
    let [ExceptHandler::ExceptHandler(failure)] = attempt.handlers.as_slice() else {
        return None;
    };
    (!attempt.is_star
        && attempt.finalbody.is_empty()
        && failure.name.is_none()
        && !has_assignment(failure.type_.as_deref()?))
    .then_some(&failure.body)
}

fn reads(value: &Expr, name: &str) -> bool {
    !has_assignment(value) && inputs(value).any(|n| n == name)
}

/// A prepared argument belongs with the call whose success is reported.
/// Preserve the preparation outside the try and the precise handler type.
fn status<'a>(setup: &'a Stmt, flag: &'a Stmt, attempt: &'a StmtTry) -> Option<Site<'a>> {
    let (temporary, prepare @ Expr::Call(_)) = assignment(setup)? else {
        return None;
    };
    let (result, Expr::BooleanLiteral(success)) = assignment(flag)? else {
        return None;
    };
    let (target, Expr::BooleanLiteral(failure)) = assignment(only(handler(attempt)?)?)? else {
        return None;
    };
    let action = &only(&attempt.body)?.as_expr_stmt()?.value;
    let call = action.as_call_expr()?;
    let receiver = match call.func.as_ref() {
        Expr::Name(_) => None,
        Expr::Attribute(attr) => Some(attr.value.as_name_expr()?.id.as_str()),
        _ => return None,
    };
    let ExceptHandler::ExceptHandler(catch) = only(&attempt.handlers)?;
    (attempt.orelse.is_empty()
        && ruff_python_ast::helpers::is_dotted_name(catch.type_.as_deref()?)
        && result == target
        && temporary != result
        && success.value != failure.value
        && !super::mutation::has_write(prepare)
        && !super::mutation::has_write(action)
        && !reads(prepare, temporary)
        && !reads(action, result)
        && call
            .arguments
            .iter_source_order()
            .any(|arg| matches!(arg.value(), Expr::Name(name) if name.id == temporary)))
    .then_some(Site::Attempt {
        temporary,
        result,
        receiver,
    })
}

/// A scratch name can recur in independent attempts. Each must bind it
/// before use, and there must be no reads outside those operations.
fn private_argument(name: &str, syntax: &Syntax) -> bool {
    syntax.mentions.get(name).is_some_and(|mentions| {
        mentions.iter().all(|at| {
            syntax.operations.0.iter().any(|(range, site)| {
                matches!(site, Site::Attempt { temporary, .. } if *temporary == name)
                    && range.contains_range(*at)
            })
        })
    })
}

fn returned_call(body: &[Stmt]) -> Option<&ExprCall> {
    only(body)?
        .as_return_stmt()?
        .value
        .as_deref()?
        .as_call_expr()
}

fn common_receiver<'a>(first: &'a ExprCall, last: &ExprCall) -> Option<&'a Expr> {
    let source = first.func.as_attribute_expr()?;
    let target = last.func.as_attribute_expr()?;
    (source.attr != target.attr
        && ComparableExpr::from(source.value.as_ref())
            == ComparableExpr::from(target.value.as_ref()))
    .then_some(&source.value)
}

/// A failed parse and a failed precondition choose the very same fallback.
/// Follow the input through consecutive conversions to the successful exit.
fn conversion(choice: &StmtIf, op: &mut Operation) -> Option<()> {
    let ([other], [setup @ .., Stmt::Try(attempt)]) =
        (choice.elif_else_clauses.as_slice(), choice.body.as_slice())
    else {
        return None;
    };
    let failure = handler(attempt)?;
    let fallback = returned_call(failure)?;
    let success = returned_call(&attempt.orelse)?;
    let input = only(&fallback.arguments.args)?.as_name_expr()?.id.as_str();
    if other.test.is_some()
        || setup.is_empty()
        || !reads(&choice.test, input)
        || !fallback.arguments.keywords.is_empty()
        || !success.arguments.keywords.is_empty()
        || ComparableStmt::from(only(&other.body)?) != ComparableStmt::from(only(failure)?)
        || any_over_body(&choice.body, Expr::is_named_expr)
    {
        return None;
    }
    let mut previous = input;
    let mut callees = HashSet::from([
        fallback.func.as_name_expr()?.id.as_str(),
        success.func.as_name_expr()?.id.as_str(),
    ]);
    for stmt in setup.iter().chain(&attempt.body) {
        let (target, value @ Expr::Call(call)) = assignment(stmt)? else {
            return None;
        };
        if target == input || !reads(value, previous) {
            return None;
        }
        if let Some(name) = call.func.as_name_expr() {
            callees.insert(name.id.as_str());
        }
        previous = target;
    }
    if !matches!(success.arguments.args.as_ref(), [Expr::Name(n)] if n.id == previous)
        || !op
            .inputs
            .iter()
            .all(|n| n == input || callees.contains(n.as_str()))
    {
        return None;
    }
    let index = op.inputs.iter().position(|n| n == input)?;
    op.inputs[..=index].rotate_right(1);
    Some(())
}

/// A checked field store can precede the preparation of call options.
fn configure(guard: &StmtIf, receiver: &str, hidden: &[String]) -> Option<()> {
    let check = guard.test.as_compare_expr()?;
    let binding = check.left.as_named_expr()?;
    let name = binding.target.as_name_expr()?.id.as_str();
    let store = only(&guard.body)?.as_assign_stmt()?;
    let field = only(&store.targets)?.as_attribute_expr()?;
    (guard.elif_else_clauses.is_empty()
        && check.ops.as_ref() == [CmpOp::IsNot]
        && matches!(check.comparators.as_ref(), [Expr::NoneLiteral(_)])
        && !has_assignment(&binding.value)
        && hidden.iter().any(|n| n == name)
        && field.value.as_name_expr()?.id == receiver
        && store.value.as_name_expr()?.id == name)
        .then_some(())
}

/// Two alternative methods consume the same prepared locals and either
/// the input directly or one of its attributes. Keep the try around just
/// the first call, leaving validation and option selection before it.
fn alternate_call(test: &Expr, suite: &[Stmt], op: &mut Operation) -> Option<()> {
    let [Stmt::If(guard), setup @ .., Stmt::Try(attempt)] = suite else {
        return None;
    };
    let direct = returned_call(&attempt.body)?;
    let alternate = returned_call(handler(attempt)?)?;
    let ([Expr::Name(arg)], [Expr::Attribute(field)]) = (
        direct.arguments.args.as_ref(),
        alternate.arguments.args.as_ref(),
    ) else {
        return None;
    };
    common_receiver(direct, alternate)?;
    let receiver = arg.id.as_str();
    let options = direct
        .arguments
        .keywords
        .iter()
        .map(ComparableKeyword::from);
    let fallback = alternate
        .arguments
        .keywords
        .iter()
        .map(ComparableKeyword::from);
    if !attempt.orelse.is_empty()
        || !reads(test, receiver)
        || !op.inputs.iter().any(|n| n == receiver)
        || field.value.as_name_expr()?.id != receiver
        || !options.eq(fallback)
        || any_over_body(&suite[1..], Expr::is_named_expr)
    {
        return None;
    }
    configure(guard, receiver, &op.hidden)?;
    let mut required = HashSet::new();
    for keyword in &direct.arguments.keywords {
        let local = keyword.value.as_name_expr()?.id.as_str();
        if keyword.arg.is_none() || !op.hidden.iter().any(|n| n == local) {
            return None;
        }
        required.insert(local);
    }
    let mut initialized = HashSet::new();
    for stmt in setup {
        match stmt {
            Stmt::Expr(s) if s.value.as_attribute_expr()?.value.as_name_expr()?.id == receiver => {}
            Stmt::If(branch) => {
                for update in actions(branch) {
                    if !initialized.contains(assignment(update)?.0) {
                        return None;
                    }
                }
            }
            _ => {
                if !initialized.insert(assignment(stmt)?.0) {
                    return None;
                }
            }
        }
    }
    if initialized != required || required.is_empty() {
        return None;
    }
    op.mutates.push(receiver.to_owned());
    Some(())
}

/// A pass in the handler is equivalent to returning None only if that
/// was still the incoming value. Require a dominating top-level default
/// and check every intervening statement, including conditional writes.
fn defaults_to_none(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    split: &Split,
) -> Option<()> {
    let [name] = split.outputs.as_slice() else {
        return None;
    };
    let range = split.range;
    // The assignment must be the only mention. A reference even in an
    // exception type or diagnostic would need the old binding.
    let mentions = syntax
        .mentions
        .get(name.as_str())?
        .iter()
        .filter(|at| range.contains_range(**at));
    if split.updated != split.outputs || !split.inputs.contains(name) || mentions.count() != 1 {
        return None;
    }
    let (before, after) = body.split_at(body.partition_point(|s| s.end() <= range.start()));
    let choice = after.first()?.as_if_stmt()?;
    let default = before
        .iter()
        .rev()
        .find(|s| matches!(assignment(s), Some((n, Expr::NoneLiteral(_))) if n == name))?;
    let flow = subject.flow;
    for stmt in &flow.blocks.first()?.statements {
        if stmt.range.start() > default.end() && stmt.range.end() < choice.start() {
            let uses = Uses::new(flow, stmt);
            if uses
                .written
                .iter()
                .chain(uses.deleted.iter())
                .any(|id| flow.names[id] == *name)
            {
                return None;
            }
        }
    }
    // Conditions preceding this arm can run even though their bodies do not.
    for (test, arm) in arms(choice) {
        if has_assignment(test) {
            return None;
        }
        if arm.first()?.start() == range.start() {
            return Some(());
        }
        if !matches!(arm, [s] if assignment(s)?.0 == name) {
            return None;
        }
    }
    None
}

/// Keep a failed lookup separate from errors computing the value or
/// issuing a diagnostic after a successful lookup.
fn optional_lookup(test: &Expr, suite: &[Stmt], op: &mut Operation) -> Option<()> {
    let ([result], [Stmt::Try(attempt)]) = (op.outputs.as_slice(), suite) else {
        return None;
    };
    let ([lookup], [Stmt::Pass(_)], [compute, tail @ ..]) = (
        attempt.body.as_slice(),
        handler(attempt)?,
        attempt.orelse.as_slice(),
    ) else {
        return None;
    };
    let (key, Expr::Call(call)) = assignment(lookup)? else {
        return None;
    };
    let (name, value) = assignment(compute)?;
    op.inputs.retain(|n| n != result);
    let [input] = op.inputs.as_slice() else {
        return None;
    };
    if name != result
        || !reads(test, input)
        || !reads(&call.func, input)
        || !reads(value, key)
        || !op.hidden.iter().any(|n| n == key)
        || any_over_body(suite, Expr::is_named_expr)
    {
        return None;
    }
    for stmt in tail {
        let guard = stmt.as_if_stmt()?;
        if !guard.elif_else_clauses.is_empty()
            || !reads(&guard.test, input)
            || !matches!(guard.body.as_slice(), [Stmt::Expr(s)] if s.value.is_call_expr())
        {
            return None;
        }
    }
    op.fallback_none = true;
    Some(())
}

/// Move only a fresh construction and the nested checks over its elements.
/// The data-flow result must exclude every loop target, even when the
/// outer target reuses the name of an input.
fn checked_value(suite: &[Stmt], op: &Operation) -> Option<()> {
    let [build, validation] = suite else {
        return None;
    };
    let (result, value) = assignment(build)?;
    if !matches!(op.outputs.as_slice(), [n] if n == result)
        || op.inputs.is_empty()
        || op.inputs.iter().any(|n| n == result || !reads(value, n))
        || value.is_name_expr()
        || any_over_body(suite, Expr::is_named_expr)
    {
        return None;
    }
    let mut next = validation;
    let mut targets = HashSet::new();
    while let Stmt::For(step) = next {
        let target = step.target.as_name_expr()?.id.as_str();
        if step.is_async
            || !step.orelse.is_empty()
            || step.iter.as_name_expr()?.id != result
            || target == result
            || !targets.insert(target)
        {
            return None;
        }
        next = only(&step.body)?;
    }
    let guard = next.as_if_stmt()?;
    if targets.len() < 2
        || !guard.elif_else_clauses.is_empty()
        || !targets.iter().all(|target| reads(&guard.test, target))
    {
        return None;
    }
    match guard.body.as_slice() {
        [Stmt::Raise(_)] => Some(()),
        [msg, Stmt::Raise(failure)] => {
            let (name, _) = assignment(msg)?;
            (op.hidden.iter().any(|n| n == name) && reads(failure.exc.as_deref()?, name))
                .then_some(())
        }
        _ => None,
    }
}

/// A read and write on the same receiver surround changes to guarded
/// entries of the loaded record. Never lift the read out of its guard.
fn saves(suite: &[Stmt], owner: &str, value: &str, hidden: &[String]) -> Option<()> {
    let [first, changes @ .., Stmt::Expr(last)] = suite else {
        return None;
    };
    let (record, Expr::Call(read)) = assignment(first)? else {
        return None;
    };
    let write = last.value.as_call_expr()?;
    if !read.arguments.is_empty()
        || !write.arguments.keywords.is_empty()
        || !matches!(write.arguments.args.as_ref(), [Expr::Name(n)] if n.id == record)
        || !reads(common_receiver(read, write)?, owner)
        || changes.is_empty()
        || !hidden.iter().any(|n| n == record)
    {
        return None;
    }
    for change in changes.chunks(2) {
        let [lookup, Stmt::If(guard)] = change else {
            return None;
        };
        let (alias, from) = assignment(lookup)?;
        let test = guard.test.as_compare_expr()?;
        let store = only(&guard.body)?.as_assign_stmt()?;
        let slot = only(&store.targets)?.as_subscript_expr()?;
        if !hidden.iter().any(|n| n == alias)
            || !reads(from, record)
            || alias == record
            || !guard.elif_else_clauses.is_empty()
            || test.ops.as_ref() != [CmpOp::In]
            || !matches!(test.comparators.as_ref(), [Expr::Name(n)] if n.id == alias)
            || slot.value.as_name_expr()?.id != alias
            || !test.left.is_literal_expr()
            || ComparableExpr::from(slot.slice.as_ref()) != ComparableExpr::from(test.left.as_ref())
            || !reads(&store.value, value)
        {
            return None;
        }
    }
    Some(())
}

fn reports(stmt: &Stmt, owner: &str, value: &str) -> bool {
    match stmt {
        Stmt::If(branch) => {
            reads(&branch.test, owner) && actions(branch).all(|s| reports(s, owner, value))
        }
        Stmt::Expr(action) => action
            .value
            .as_call_expr()
            .is_some_and(|call| reads(&call.func, owner) && reads(&action.value, value)),
        _ => false,
    }
}

fn effect<'a>(
    test: &Expr,
    suite: &'a [Stmt],
    op: &mut Operation,
    updated: &[String],
) -> Option<&'a [Stmt]> {
    let [compute, report @ .., Stmt::If(save)] = suite else {
        return None;
    };
    let (value, update @ Expr::Call(call)) = assignment(compute)? else {
        return None;
    };
    let owner = op.inputs.iter().find(|n| n.as_str() != value)?;
    if op.inputs.len() != 2
        || updated.iter().any(|n| n != owner)
        || !op.inputs.iter().any(|n| n == value)
        || !reads(test, value)
        || !reads(update, value)
        || !reads(&call.func, owner)
        || report.is_empty()
        || !report.iter().all(|s| reports(s, owner, value))
        || !save.elif_else_clauses.is_empty()
        || !reads(&save.test, owner)
        || any_over_body(suite, Expr::is_named_expr)
    {
        return None;
    }
    saves(&save.body, owner, value, &op.hidden)?;
    op.mutates = updated.to_vec();
    Some(&save.body)
}

/// The inner call uses the transformed value in the original guard.
/// Check it separately because it owns the same locals as the outer arm.
fn nested_effect(
    suite: &[Stmt],
    parent: &Operation,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Operation> {
    let child = terminal_split(subject, suite)?;
    if child.inputs != parent.inputs
        || child.moved != parent.hidden
        || !child.outputs.is_empty()
        || child
            .updated
            .iter()
            .any(|name| !parent.mutates.contains(name))
        || !child.unset.is_empty()
        || child.returns != Returns::Never
        || child.raises
        || child.awaits
        || barriers.excludes(&child)
    {
        return None;
    }
    let (start, end) = whole_lines(subject.source, child.range, newlines)?;
    Some(Operation {
        start,
        end,
        inputs: child.inputs,
        hidden: child.moved,
        mutates: child.updated,
        ..Operation::default()
    })
}

pub(super) fn candidate(
    body: &[Stmt],
    syntax: &Syntax,
    barriers: &ScopeBarriers,
    subject: &Subject,
    split: &Split,
    hidden: &[String],
    newlines: &[usize],
) -> Option<Candidate> {
    let site = syntax.operations.0.get(&split.range)?;
    let ownership = if matches!(site, Site::Loop(_) | Site::FileEdit(_)) && !split.raises {
        Ownership::Resources
    } else {
        Ownership::Ordinary
    };
    if (hidden.is_empty() && !matches!(site, Site::Attempt { .. }))
        || barriers.excludes_except(split, ownership)
    {
        return None;
    }
    let (start, end) = whole_lines(subject.source, split.range, newlines)?;
    let mut op = Operation {
        code: split.code,
        start,
        end,
        inputs: split.inputs.clone(),
        outputs: split.outputs.clone(),
        hidden: hidden.to_vec(),
        ..Operation::default()
    };
    let mut value = 4 * hidden.len();
    match (site, split.returns, split.raises) {
        (Site::Handler(choice), Returns::Always, false)
            if op.outputs.is_empty() && split.updated.is_empty() =>
        {
            conversion(choice, &mut op)?;
            op.returns_branch = true;
        }
        (Site::Arm(test, suite), Returns::Always, false)
            if op.outputs.is_empty() && split.updated.is_empty() && hidden == split.moved =>
        {
            alternate_call(test, suite, &mut op)?;
            op.returns_branch = true;
        }
        (Site::Arm(test, suite), Returns::Never, false)
            if op.outputs.is_empty() && hidden == split.moved =>
        {
            let save = effect(test, suite, &mut op, &split.updated)?;
            if let Some(child) = nested_effect(save, &op, subject, barriers, newlines) {
                op.children.push(child);
            }
        }
        (Site::Arm(test, suite), Returns::Never, false) => {
            optional_lookup(test, suite, &mut op)?;
            defaults_to_none(body, syntax, subject, split)?;
        }
        (Site::Loop(suite), Returns::Never, true) if split.updated.is_empty() => {
            checked_value(suite, &op)?;
        }
        (Site::Loop(suite), Returns::Never, false) if hidden == split.moved => {
            collection::resource_loop(suite, syntax, &op, &split.updated, barriers)?;
        }
        (Site::FileEdit(suite), Returns::Never, false)
            if split.updated.is_empty() && op.outputs.is_empty() && hidden == split.moved =>
        {
            stream::file_edit(suite, syntax, &op, barriers)?;
        }
        (
            Site::Attempt {
                temporary,
                result,
                receiver,
            },
            Returns::Never,
            false,
        ) if split.updated.is_empty()
            && split.inputs.len() <= 3
            && split.moved == [*temporary]
            && split.outputs == [*result]
            && !split
                .inputs
                .iter()
                .any(|name| Some(name.as_str()) == *receiver)
            && !subject
                .flow
                .parameters
                .iter()
                .any(|id| subject.flow.names[id] == *temporary)
            && private_argument(temporary, syntax) =>
        {
            value = 5;
        }
        (Site::Probes(suite, choice), Returns::Never, false)
            if split.updated.is_empty() && hidden == split.moved =>
        {
            scans::paired_flags(suite, choice, &mut op)?;
        }
        _ => return None,
    }
    Some(Candidate {
        is_known: true,
        range: split.range,
        substantive: None,
        size: match site {
            Site::Arm(_, suite)
            | Site::Loop(suite)
            | Site::Probes(suite, _)
            | Site::FileEdit(suite) => suite.len(),
            Site::Handler(_) => 1,
            Site::Attempt { .. } => 3,
        },
        value: value.checked_sub(op.inputs.len())?,
        op,
    })
}
