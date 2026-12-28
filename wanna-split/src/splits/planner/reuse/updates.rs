//! Repeated loops act on different owners and finish each independently.
use super::super::{
    assignment,
    mutation::{self, has_write},
    related, sibling_split, whole_lines, Operation, Returns,
};
use super::{Roles, ScopeBarriers, Subject, Syntax};
use ruff_python_ast::{
    comparable::{ComparableExpr, ComparableStmt},
    helpers::{any_over_body, any_over_expr, is_dotted_name},
    visitor::transformer::Transformer,
    Expr, Stmt,
};
use ruff_text_size::Ranged;
use std::cell::Cell;

/// The stored value must depend on a read of the same record field.
fn reads_field(value: &Expr, item: &str, key: &Expr) -> bool {
    let key = ComparableExpr::from(key);
    let record = |obj: &Expr| matches!(obj, Expr::Name(n) if n.id == item);
    any_over_expr(value, |e| match e {
        Expr::Subscript(s) => record(&s.value) && ComparableExpr::from(s.slice.as_ref()) == key,
        Expr::Call(c) => {
            matches!(c.func.as_ref(), Expr::Attribute(m)
            if m.attr.as_str() == "get" && record(&m.value))
                && c.arguments
                    .args
                    .first()
                    .is_some_and(|k| ComparableExpr::from(k) == key)
        }
        _ => false,
    })
}

fn update(body: &[Stmt]) -> Option<(&str, &str)> {
    let [Stmt::For(step), Stmt::Expr(finish)] = body else {
        return None;
    };
    let [Stmt::Assign(write)] = step.body.as_slice() else {
        return None;
    };
    let [Expr::Subscript(field)] = write.targets.as_slice() else {
        return None;
    };
    let item = field.value.as_name_expr()?.id.as_str();
    let iter = step.iter.as_call_expr()?;
    let owner = iter
        .func
        .as_attribute_expr()?
        .value
        .as_name_expr()?
        .id
        .as_str();
    let call = finish.value.as_call_expr()?;
    let targets = match step.target.as_ref() {
        Expr::Name(_) => std::slice::from_ref(step.target.as_ref()),
        Expr::Tuple(t) => t.elts.as_slice(),
        _ => return None,
    };
    if step.is_async
        || !step.orelse.is_empty()
        || targets
            .iter()
            .any(|e| !matches!(e, Expr::Name(n) if n.id != owner))
        || !targets
            .iter()
            .any(|e| matches!(e, Expr::Name(n) if n.id == item))
        || !iter.arguments.args.iter().all(Expr::is_literal_expr)
        || iter
            .arguments
            .keywords
            .iter()
            .any(|k| k.arg.is_none() || !k.value.is_literal_expr())
        || !(field.slice.is_name_expr() || field.slice.is_literal_expr())
        || has_write(&write.value)
        || has_write(&finish.value)
        || !reads_field(&write.value, item, &field.slice)
        || !is_dotted_name(&call.func)
        || !call.arguments.keywords.is_empty()
        || !matches!(call.arguments.args.as_ref(), [Expr::Name(n)] if n.id == owner)
    {
        return None;
    }
    Some((owner, item))
}

/// A checked expansion adds values to one accumulator and then converts
/// it. Its source is the first expression evaluated by the loop, even in
/// an eager list comprehension. The initializer stays in the caller.
fn expansion<'a>(init: &Stmt, body: &'a [Stmt]) -> Option<(&'a str, &'a str, &'a Expr)> {
    let [Stmt::For(step), finish] = body else {
        return None;
    };
    let (owner, result @ Expr::Call(_)) = assignment(finish)? else {
        return None;
    };
    let (target, Expr::Call(_)) = assignment(init)? else {
        return None;
    };
    let item = step.target.as_name_expr()?.id.as_str();
    let [setup @ .., Stmt::If(guard), Stmt::Expr(action)] = step.body.as_slice() else {
        return None;
    };
    let call = action.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let bucket = method.value.as_subscript_expr()?;
    let source = match step.iter.as_ref() {
        Expr::ListComp(list) => &list.generators.first()?.iter,
        other => other,
    };
    if target != owner
        || step.is_async
        || !step.orelse.is_empty()
        || setup.is_empty()
        || !setup
            .iter()
            .all(|s| assignment(s).is_some_and(|(n, _)| n != owner))
        || !guard.elif_else_clauses.is_empty()
        || !matches!(guard.body.as_slice(), [Stmt::Raise(_)])
        || bucket.value.as_name_expr()?.id != owner
        || !matches!(method.attr.as_str(), "add" | "append" | "extend" | "update")
        || !call.arguments.keywords.is_empty()
        || !matches!(call.arguments.args.as_ref(), [arg] if !arg.is_starred_expr())
        || any_over_body(body, |e| {
            e.range() != action.value.range() && mutation::writes(e)
        })
        || !related::reads(result, owner)
    {
        return None;
    }
    Some((owner, item, source))
}

fn site(
    init: Option<&Stmt>,
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<(Vec<Stmt>, Operation)> {
    let (owner, item, source) = if body[1].is_assign_stmt() {
        let (owner, item, source) = expansion(init?, body)?;
        (owner, item, Some(source))
    } else {
        let (owner, item) = update(body)?;
        (owner, item, None)
    };
    let range = body[0].range().cover(body[1].range());
    let statements = subject
        .flow
        .blocks
        .first()?
        .statements
        .windows(2)
        .find(|s| s[0].range.start() == range.start() && s[1].range.end() == range.end())?;
    let split = sibling_split(subject, statements, range)?;
    if split.returns != Returns::Never
        || split.awaits
        || (source.is_none() && (split.raises || !split.outputs.is_empty()))
        || !split.unset.is_empty()
        || split.updated.iter().any(|n| n != owner)
        || split.inputs.len() > 5
        || !split.moved.iter().any(|n| n == item)
        || barriers.excludes(&split)
    {
        return None;
    }
    let mut args = split.inputs;
    let position = args.iter().position(|n| n == owner)?;
    args[..=position].rotate_right(1);
    let names = if let Some(source) = source {
        let root = match source {
            Expr::Attribute(field) => field.value.as_name_expr()?,
            _ => source.as_name_expr()?,
        };
        let name = root.id.as_str();
        if split.outputs != [owner]
            || args.len() != 2
            || args[1] != name
            || syntax
                .mentions
                .get(name)?
                .iter()
                .any(|r| range.contains_range(*r) && *r != root.range())
        {
            return None;
        }
        if let Expr::Attribute(field) = source {
            args[1] = format!("{name}.{}", field.attr);
        }
        [name, owner, ""]
    } else {
        [owner, "", item]
    };
    let roles = Roles {
        names,
        source: source.map(Ranged::range),
        unsupported: Cell::new(false),
    };
    let mut normalized = body.to_vec();
    if source.is_some() {
        // Compare the initializers too, without moving their evaluation.
        normalized.insert(0, init?.clone());
    }
    roles.visit_body(&mut normalized);
    if roles.unsupported.get() {
        return None;
    }
    let (start, end) = whole_lines(subject.source, range, newlines)?;
    let hidden = split
        .moved
        .into_iter()
        .filter(|n| {
            syntax.confined(n, range)
                && !subject
                    .flow
                    .parameters
                    .iter()
                    .any(|id| subject.flow.names[id] == *n)
        })
        .collect();
    Some((
        normalized,
        Operation {
            start,
            end,
            inputs: args,
            outputs: split.outputs,
            hidden,
            mutates: vec![owner.to_owned()],
            ..Operation::default()
        },
    ))
}

pub(in super::super) fn record_updates(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    if !syntax.recursive.is_empty() || body.len() > 120 {
        return None;
    }
    // Check every call site independently. Intervening statements still
    // run in place and can change an argument between calls.
    let candidates = body
        .windows(2)
        .enumerate()
        .filter(|(_, w)| matches!(w, [Stmt::For(_), Stmt::Expr(_) | Stmt::Assign(_)]));
    if candidates.clone().take(2).count() < 2 {
        return None;
    }
    let sites: Vec<_> = candidates
        .filter_map(|(i, w)| {
            site(
                i.checked_sub(1).map(|j| &body[j]),
                w,
                syntax,
                subject,
                barriers,
                newlines,
            )
        })
        .collect();
    for (index, (template, first)) in sites.iter().enumerate() {
        let mut group: Vec<_> = sites[index..]
            .iter()
            .filter(|(body, op)| {
                (!first.outputs.is_empty() || first.inputs[1..] == op.inputs[1..])
                    && template
                        .iter()
                        .map(ComparableStmt::from)
                        .eq(body.iter().map(ComparableStmt::from))
            })
            .map(|(_, op)| op.clone())
            .collect();
        if group.iter().any(|op| op.mutates != first.mutates) {
            for op in &mut group {
                op.reuse = Some(first.start);
            }
            return Some(group);
        }
    }
    None
}
