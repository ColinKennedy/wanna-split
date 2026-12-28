//! A selection policy or a set of declarations owned by a single receiver.
use super::{
    assignment, closure::stable, mutation::method, related, scope::ScopeBarriers, sibling_split,
    whole_lines, Operation, Split, Subject, Syntax,
};
use ruff_python_ast::{Arguments, BoolOp, Expr, Stmt};
use ruff_text_size::Ranged;
use std::collections::HashSet;

fn root(mut value: &Expr) -> Option<&str> {
    while let Expr::Attribute(attr) = value {
        value = &attr.value;
    }
    Some(value.as_name_expr()?.id.as_str())
}

/// A setup call passes a single local, possibly with literal options.
fn setup_argument(statement: &Stmt) -> Option<(&str, &str)> {
    let call = statement.as_expr_stmt()?.value.as_call_expr()?;
    let [options @ .., Expr::Name(target)] = call.arguments.args.as_ref() else {
        return None;
    };
    if !call.arguments.keywords.is_empty() || !options.iter().all(Expr::is_literal_expr) {
        return None;
    }
    Some((root(&call.func)?, target.id.as_str()))
}

/// Private values can need setup between their creation and final use.
/// Keep calls such as `configure(parser)` in place. They produce no
/// assignment for the ordinary dependency walk to follow.
pub(super) fn prepares_call(body: &[Stmt], split: &Split, hidden: &[String]) -> bool {
    let [output] = split.outputs.as_slice() else {
        return false;
    };
    if hidden.len() < 2 || split.moved != hidden || !split.updated.is_empty() {
        return false;
    }
    let Some(([setup @ .., last], _)) = related::top_level(body, split) else {
        return false;
    };
    let Some((name, result @ Expr::Call(finish))) = assignment(last) else {
        return false;
    };
    let Some(receiver) = finish
        .func
        .as_attribute_expr()
        .and_then(|a| a.value.as_name_expr())
    else {
        return false;
    };
    if name != output || !hidden.iter().any(|n| receiver.id == n.as_str()) {
        return false;
    }
    // Every temporary must reach the last call directly. A discarded
    // call may act on one of them but must not take unrelated inputs.
    let mut created = Vec::new();
    let mut configured = false;
    for stmt in setup {
        if let Some((local, value)) = assignment(stmt) {
            if !hidden.iter().any(|n| n == local)
                || created.contains(&local)
                || !related::reads(result, local)
                || super::mutation::has_write(value)
            {
                return false;
            }
            created.push(local);
            continue;
        }
        let Some((callee, target)) = setup_argument(stmt) else {
            return false;
        };
        if !created.contains(&target)
            || split.inputs.iter().any(|n| n == callee)
            || created.contains(&callee)
        {
            return false;
        }
        configured |= receiver.id == target;
    }
    configured && created.len() == hidden.len()
}

/// Require both an item method and a keyed lookup. Every other condition
/// must still describe the same item, with no dynamic keys or arguments.
fn filters(tests: &[Expr], item: &str) -> bool {
    let mut method = false;
    let mut lookup = false;
    for test in tests {
        let clauses = match test {
            Expr::BoolOp(op) if op.op == BoolOp::And => op.values.as_slice(),
            _ => std::slice::from_ref(test),
        };
        for clause in clauses {
            let value = match clause {
                Expr::Compare(cmp) if matches!(cmp.comparators.as_ref(), [other] if other.is_literal_expr()) => {
                    cmp.left.as_ref()
                }
                _ => clause,
            };
            match value {
                Expr::Call(call)
                    if call.func.is_attribute_expr()
                        && root(&call.func) == Some(item)
                        && call.arguments.args.iter().all(Expr::is_literal_expr)
                        && call.arguments.keywords.is_empty() =>
                {
                    method = true
                }
                Expr::Subscript(index)
                    if root(&index.value) == Some(item) && index.slice.is_literal_expr() =>
                {
                    lookup = true
                }
                Expr::Attribute(_) if root(value) == Some(item) => {}
                _ => return false,
            }
        }
    }
    method && lookup
}

pub(super) fn setup(body: &[Stmt], split: &Split) -> bool {
    if !split.inputs.is_empty()
        || !split.outputs.is_empty()
        || !split.moved.is_empty()
        || !split.updated.is_empty()
    {
        return false;
    }
    let [Stmt::Assign(assign), first, second, ..] = crate::functions::skip_docstring(body) else {
        return false;
    };
    if assign.range() != split.range
        || ![first, second]
            .iter()
            .any(|s| matches!(s, Stmt::If(_) | Stmt::Try(_) | Stmt::For(_)))
    {
        return false;
    }
    let ([target @ Expr::Attribute(_)], Expr::ListComp(list)) =
        (assign.targets.as_slice(), assign.value.as_ref())
    else {
        return false;
    };
    let [clause] = list.generators.as_slice() else {
        return false;
    };
    let (Some(owner), Some(source), Expr::Name(binding)) =
        (root(target), root(&clause.iter), &clause.target)
    else {
        return false;
    };
    let item = binding.id.as_str();
    !clause.is_async
        && owner != source
        && owner != item
        && source != item
        && list.elt.is_attribute_expr()
        && root(&list.elt) == Some(item)
        && filters(&clause.ifs, item)
}

fn call(stmt: &Stmt) -> Option<(&str, &str, &Arguments)> {
    method(&stmt.as_expr_stmt()?.value)
}

/// Each entry has a distinct key and metadata. A uniform table is already
/// easy to scan, so look for differences in the options within a section.
fn varied_options(rows: &[Stmt]) -> Option<bool> {
    let mut keys = HashSet::new();
    let mut layouts = HashSet::new();
    for row in rows {
        let (_, _, args) = call(row)?;
        if !args.args.iter().all(Expr::is_string_literal_expr)
            || !keys.insert(args.args.first()?.as_string_literal_expr()?.value.to_str())
            || args.keywords.is_empty()
        {
            return None;
        }
        let mut options = Vec::new();
        for kw in &args.keywords {
            if !kw.value.is_literal_expr() && !kw.value.is_name_expr() {
                return None;
            }
            options.push(kw.arg.as_ref()?.as_str());
        }
        options.sort_unstable();
        layouts.insert(options);
    }
    Some(layouts.len() > 1)
}

/// Sibling objects constructed by the same factory have separate sets of
/// declarations. A different method registers a distinct action at the end
/// of each set. Later calls shared by the siblings stay in the caller.
pub(super) fn parallel(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    if body.len() > 120 || !syntax.recursive.is_empty() {
        return None;
    }
    let body = crate::functions::skip_docstring(body);
    let statements = &subject.flow.blocks.first()?.statements;
    let (setup, mut rest) = body.split_at(body.iter().position(|s| call(s).is_some())?);
    let mut template = None;
    let mut keys = HashSet::new();
    let mut actions = HashSet::new();
    let mut varied = false;
    let mut ops = Vec::<Operation>::new();
    while let Some((owner, entry, _)) = rest.first().and_then(call) {
        let count = rest
            .iter()
            .take_while(
                |s| matches!(call(s), Some((name, method, _)) if name == owner && method == entry),
            )
            .count();
        if count < 2 || ops.iter().any(|op| op.mutates == [owner]) {
            break;
        }
        let Some((_, factory)) = setup
            .iter()
            .filter_map(assignment)
            .find(|(name, _)| *name == owner)
        else {
            break;
        };
        let (receiver, finish, args) = call(rest.get(count)?)?;
        let [kw] = args.keywords.as_ref() else {
            return None;
        };
        let (parent, builder, init) = method(factory)?;
        let shape = (parent, builder, entry, finish, kw.arg.as_ref()?.as_str());
        let range = rest[0].range().cover(rest[count].range());
        // Through the final registration, the only mentions of the local
        // must be its binding and the receiver of each of these calls.
        let mentions = syntax
            .mentions
            .get(owner)?
            .iter()
            .filter(|at| at.end() <= range.end());
        if receiver != owner
            || !args.args.is_empty()
            || !actions.insert(kw.value.as_name_expr()?.id.as_str())
            || !keys.insert(init.args.first()?.as_string_literal_expr()?.value.to_str())
            || *template.get_or_insert(shape) != shape
            || !stable(subject.flow, parent)
            || !stable(subject.flow, owner)
            || mentions.count() != count + 2
        {
            return None;
        }
        varied |= varied_options(&rest[..count])?;
        let offset = body.len() - rest.len();
        let split = sibling_split(subject, statements.get(offset..=offset + count)?, range)?;
        if split.inputs != [owner] || !split.unset.is_empty() || barriers.excludes(&split) {
            return None;
        }
        let (start, end) = whole_lines(subject.source, range, newlines)?;
        ops.push(Operation {
            start,
            end,
            inputs: split.inputs,
            mutates: vec![owner.to_owned()],
            ..Operation::default()
        });
        rest = &rest[count + 1..];
    }
    (varied && ops.len() >= 2).then_some(ops)
}
