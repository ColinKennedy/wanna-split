//! Keep the conditions visible when only a complete set of bodies is useful.
pub(super) mod generators;

use super::{
    assignment, inputs, scope::ScopeBarriers, terminal_split, whole_lines, Operation, Returns,
    Subject, Syntax,
};
use crate::dataflow::has_assignment;
use ruff_python_ast::{helpers::any_over_body, Expr, Stmt, StmtIf};
use ruff_text_size::Ranged;
use std::collections::HashSet;

fn reads(expr: &Expr, name: &str) -> bool {
    !has_assignment(expr) && inputs(expr).any(|n| n == name)
}

/// Checks inside either helper must leave the surrounding bindings intact.
fn alternatives(branch: &StmtIf) -> Option<impl Iterator<Item = &[Stmt]>> {
    let clauses = &branch.elif_else_clauses;
    if has_assignment(&branch.test)
        || clauses
            .iter()
            .any(|c| c.test.as_ref().is_some_and(has_assignment))
    {
        return None;
    }
    Some(std::iter::once(branch.body.as_slice()).chain(clauses.iter().map(|c| c.body.as_slice())))
}

/// A call used as a value may also change a container, even through a
/// field or alias. The only writes this plan describes are field stores.
fn changes_container(expr: &Expr) -> bool {
    let Some(method) = expr
        .as_call_expr()
        .and_then(|call| call.func.as_attribute_expr())
    else {
        return false;
    };
    matches!(
        method.attr.as_str(),
        "add"
            | "append"
            | "appendleft"
            | "clear"
            | "difference_update"
            | "discard"
            | "extend"
            | "extendleft"
            | "insert"
            | "intersection_update"
            | "pop"
            | "popitem"
            | "popleft"
            | "remove"
            | "reverse"
            | "rotate"
            | "setdefault"
            | "sort"
            | "symmetric_difference_update"
            | "update"
            | "__delitem__"
            | "__setitem__"
    )
}

/// Check the whole suite, including paths where a local is never assigned.
/// A partial return is usable only in the dispatch followed by return None.
fn operation(
    body: &[Stmt],
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Operation> {
    let split = terminal_split(subject, body)?;
    if split.inputs.len() != 2
        || split.moved.len() < 2
        || split.updated != split.outputs
        || !split.unset.is_empty()
        || split.awaits
        || split.raises
        || split.returns == Returns::Always
        || barriers.excludes(&split)
        || any_over_body(body, changes_container)
        || subject
            .flow
            .parameters
            .iter()
            .any(|id| split.moved.contains(&subject.flow.names[id]))
    {
        return None;
    }
    let (start, end) = whole_lines(subject.source, split.range, newlines)?;
    Some(Operation {
        start,
        end,
        inputs: split.inputs,
        outputs: split.outputs,
        hidden: split.moved,
        returns_or_none: split.returns != Returns::Never,
        ..Operation::default()
    })
}

/// A decision tree has no effects after an early return. Count the
/// value-producing exits, allowing explicit None as well as fallthrough.
fn outcomes(body: &[Stmt]) -> Option<usize> {
    let mut count = 0;
    for stmt in body {
        match stmt {
            Stmt::Return(ret) => {
                if let Some(value) = &ret.value {
                    if has_assignment(value) {
                        return None;
                    }
                    count += usize::from(!value.is_none_literal_expr());
                }
            }
            Stmt::If(branch) => {
                for suite in alternatives(branch)? {
                    count += outcomes(suite)?;
                }
            }
            _ => return None,
        }
    }
    Some(count)
}

/// Keep the object lookups with the decisions that use their results.
fn decides(body: &[Stmt], receiver: &str, op: &Operation, syntax: &Syntax) -> Option<()> {
    let (lookups, decisions) = body.split_at_checked(op.hidden.len())?;
    let start = decisions.first()?.start();
    for lookup in lookups {
        let (name, value) = assignment(lookup)?;
        if !op.hidden.iter().any(|n| n == name)
            || !reads(value, receiver)
            || !syntax
                .mentions
                .get(name)?
                .iter()
                .any(|at| at.start() >= start)
        {
            return None;
        }
    }
    (outcomes(decisions)? >= 2).then_some(())
}

/// One lookup gates several writes to the selected object. Any extra
/// locals must derive from that lookup and contribute to the fields.
fn updates(body: &[Stmt], receiver: &str, op: &Operation) -> Option<()> {
    let [lookup, Stmt::If(guard)] = body else {
        return None;
    };
    let (key, value) = assignment(lookup)?;
    if !op.hidden.iter().any(|n| n == key)
        || !guard.elif_else_clauses.is_empty()
        || !op.inputs.iter().all(|name| reads(value, name))
        || !reads(&guard.test, receiver)
        || !reads(&guard.test, key)
    {
        return None;
    }
    let mut fields = HashSet::new();
    let mut used = HashSet::new();
    for stmt in &guard.body {
        let Stmt::Assign(store) = stmt else {
            return None;
        };
        match store.targets.as_slice() {
            [Expr::Name(local)]
                if local.id != key
                    && op.hidden.iter().any(|n| n == local.id.as_str())
                    && reads(&store.value, key) => {}
            [Expr::Attribute(field)]
                if field.value.as_name_expr()?.id == receiver
                    && fields.insert(field.attr.as_str())
                    && !has_assignment(&store.value) =>
            {
                used.extend(inputs(&store.value));
            }
            _ => return None,
        }
    }
    (fields.len() >= 2 && op.hidden.iter().all(|n| used.contains(n.as_str()))).then_some(())
}

pub(super) fn dispatch(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    let [.., Stmt::If(branch), Stmt::Return(fallback)] = body else {
        return None;
    };
    let [other] = branch.elif_else_clauses.as_slice() else {
        return None;
    };
    if other.test.is_some()
        || !fallback.value.as_deref()?.is_none_literal_expr()
        || !syntax.recursive.is_empty()
        || body.len() > 120
    {
        return None;
    }
    let mut result = operation(&branch.body, subject, barriers, newlines)?;
    let mut effect = operation(&other.body, subject, barriers, newlines)?;
    let mut common = result.inputs.iter().filter(|n| effect.inputs.contains(n));
    let receiver = common.next()?.clone();
    if common.next().is_some()
        || !reads(&branch.test, &receiver)
        || !result.returns_or_none
        || effect.returns_or_none
        || !result.outputs.is_empty()
        || !effect.outputs.is_empty()
    {
        return None;
    }
    for (op, suite) in [(&mut result, &branch.body), (&mut effect, &other.body)] {
        let range = suite.first()?.range().cover(suite.last()?.range());
        if !op.hidden.iter().all(|name| syntax.confined(name, range)) {
            return None;
        }
        if op.inputs[0] != receiver {
            op.inputs.swap(0, 1);
        }
    }
    decides(&branch.body, &receiver, &result, syntax)?;
    updates(&other.body, &receiver, &effect)?;
    effect.mutates.push(receiver);
    Some(vec![result, effect])
}
