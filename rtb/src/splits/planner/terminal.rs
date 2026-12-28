//! A checked lookup and the construction of its successful result are
//! separate jobs. The caller can return the builder call directly.
use super::{assignment, inputs, mutation::has_write, Split, Syntax};
use crate::dataflow::has_assignment;
use ruff_python_ast::{Expr, Stmt};
use ruff_text_size::Ranged;
use std::collections::HashSet;

/// An entry check on a parameter alone would leave a wrapper. Keep both
/// the computation (possibly inside a try) and its failure policy visible.
fn checked_input<'a>(before: &'a [Stmt], split: &Split) -> Option<&'a str> {
    let [.., lookup, Stmt::If(guard)] = before else {
        return None;
    };
    if !guard.elif_else_clauses.is_empty()
        || !matches!(guard.body.last(), Some(Stmt::Return(_) | Stmt::Raise(_)))
        || has_assignment(&guard.test)
    {
        return None;
    }
    let producer = match lookup {
        Stmt::Try(attempt) if attempt.orelse.is_empty() && attempt.finalbody.is_empty() => {
            attempt.body.last()?
        }
        other => other,
    };
    let (name, Expr::Call(_)) = assignment(producer)? else {
        return None;
    };
    (split.inputs.iter().any(|n| n == name) && inputs(&guard.test).any(|n| n == name))
        .then_some(name)
}

/// Passing the result alone could just report it. For an external call
/// require it to take data from the checked input as well. This is
/// evidence of related work, not a guarantee that a call mutates anything.
fn acts_on(stmt: &Stmt, name: &str, input: &str) -> bool {
    let direct = |e: &Expr| matches!(e, Expr::Name(n) if n.id == name);
    match stmt {
        Stmt::Assign(a) if !has_assignment(&a.value) => match a.targets.as_slice() {
            [Expr::Subscript(s)] => direct(&s.value) && !has_assignment(&s.slice),
            [Expr::Attribute(a)] => direct(&a.value),
            _ => false,
        },
        Stmt::Expr(s) if !has_assignment(&s.value) => {
            let Some(call) = s.value.as_call_expr() else {
                return false;
            };
            matches!(call.func.as_ref(), Expr::Attribute(a) if direct(&a.value))
                || ((call.arguments.args.iter().any(direct)
                    || call.arguments.keywords.iter().any(|k| direct(&k.value)))
                    && inputs(&s.value).any(|n| n == input))
        }
        _ => false,
    }
}

/// Keep incidental calls like trace(repr(items)) in place. Inside a
/// branch, a message with literal arguments can precede the actual work.
fn accompanies(stmt: &Stmt, name: &str, in_branch: bool) -> bool {
    let Stmt::Expr(s) = stmt else { return false };
    let Some(call) = s.value.as_call_expr() else {
        return false;
    };
    !has_assignment(&s.value)
        && (inputs(&s.value).any(|n| n == name)
            || (in_branch
                && !call.arguments.args.is_empty()
                && call.arguments.args.iter().all(Expr::is_literal_expr)
                && call.arguments.keywords.is_empty()))
}

fn derives(value: &Expr, from: &str) -> bool {
    !value.is_name_expr() && !has_assignment(value) && inputs(value).any(|n| n == from)
}

/// Keep the decision, one shared setup and the per-item transformation
/// together. Without that setup a final comprehension is already compact.
pub(super) fn optional_map(body: &[Stmt], syntax: &Syntax, split: &Split) -> Option<String> {
    let [earlier @ .., Stmt::If(branch), Stmt::Return(ret)] = body else {
        return None;
    };
    if branch.start() != split.range.start()
        || ret.end() != split.range.end()
        || !branch.elif_else_clauses.is_empty()
        || !split.updated.is_empty()
        || split.inputs.len() != 2
        || !earlier.iter().any(Stmt::is_for_stmt)
    {
        return None;
    }
    let [setup, transform] = branch.body.as_slice() else {
        return None;
    };
    let (temp, source @ Expr::Call(call)) = assignment(setup)? else {
        return None;
    };
    let (collection, Expr::ListComp(map)) = assignment(transform)? else {
        return None;
    };
    let [clause] = map.generators.as_slice() else {
        return None;
    };
    let item = clause.target.as_name_expr()?.id.as_str();
    let config = split.inputs.iter().find(|n| n.as_str() != collection)?;
    (ret.value.as_ref()?.as_name_expr()?.id == collection
        && split.inputs.iter().any(|n| n == collection)
        && clause.iter.as_name_expr()?.id == collection
        && clause.ifs.is_empty()
        && !clause.is_async
        && syntax.confined(temp, split.range)
        && item != temp
        && inputs(&branch.test).any(|n| n == config)
        && inputs(&call.func).any(|n| n == config)
        && derives(&map.elt, item)
        && derives(&map.elt, temp)
        && !has_write(&branch.test)
        && !has_write(source)
        && !has_write(&map.elt))
    .then(|| collection.to_owned())
}

pub(super) fn builder(body: &[Stmt], syntax: &Syntax, split: &mut Split) -> Option<String> {
    if split.moved.len() < 2 || !split.outputs.is_empty() || !split.updated.is_empty() {
        return None;
    }
    let (before, tail) = body.split_at(body.partition_point(|s| s.end() <= split.range.start()));
    let [steps @ .., Stmt::Return(ret)] = tail else {
        return None;
    };
    if steps.first()?.start() != split.range.start() || ret.end() != split.range.end() {
        return None;
    }
    let result = ret.value.as_deref()?.as_name_expr()?.id.as_str();
    let input = checked_input(before, split)?;
    if split.moved.iter().all(|n| syntax.confined(n, split.range)) {
        if let Some(output) = super::products::finalized(steps, result, input, split) {
            // Show the resource that just passed the caller's check first.
            split.inputs.sort_by_key(|name| name != input);
            return Some(output);
        }
    }
    let mut current = input;
    let mut built = HashSet::new();
    let mut branches = 0;
    for (index, step) in steps.iter().enumerate() {
        if let Some((local, value)) = assignment(step) {
            // Follow one chain of new private values. Reusing a spelling
            // or inserting an independent calculation breaks the chain.
            if !split.moved.iter().any(|n| n == local)
                || !syntax.confined(local, split.range)
                || !built.insert(local)
                || !derives(value, current)
            {
                return None;
            }
            current = local;
        } else if let Stmt::If(branch) = step {
            let (action, calls) = branch.body.split_last()?;
            if !branch.elif_else_clauses.is_empty()
                || has_assignment(&branch.test)
                || !calls.iter().all(|s| accompanies(s, current, true))
            {
                return None;
            }
            if index == 0 {
                // Local preparation can replace the checked value on one
                // path. It cannot escape because the caller returns here.
                let (target, value) = assignment(action)?;
                if target != input || !derives(value, input) {
                    return None;
                }
            } else if current == result && acts_on(action, result, input) {
                branches += 1;
            } else {
                return None;
            }
        } else if current == input
            || !(acts_on(step, current, input) || accompanies(step, current, false))
        {
            return None;
        }
    }
    (current == result && branches >= 2).then(|| result.to_owned())
}
