//! Two ordered contributions to one list, or matching record layouts
//! written once to a list and once through the rows aligned with it.
use super::super::{
    assignment, inputs, mutation::changes_container, scope::ScopeBarriers,
    sections::append_receiver, Syntax,
};
use ruff_python_ast::{
    comparable::ComparableExpr, helpers::any_over_body, Expr, ExprCall, Stmt, StmtFor,
};
use std::collections::HashSet;

fn append(stmt: &Stmt) -> Option<(&str, &Expr)> {
    let call = stmt.as_expr_stmt()?.value.as_call_expr()?;
    let item = call.arguments.args.first()?;
    (!item.is_starred_expr()).then_some((append_receiver(call)?.id.as_str(), item))
}

fn pair(expr: &Expr) -> Option<(&str, &str)> {
    let [Expr::Name(a), Expr::Name(b)] = expr.as_tuple_expr()?.elts.as_slice() else {
        return None;
    };
    (a.id != b.id).then_some((a.id.as_str(), b.id.as_str()))
}

/// Every local assignment must feed a later decision or field. A skip
/// stays inside the moved loop. Other effects cannot hide among the setup.
fn prepares<'a>(body: &'a [Stmt], needed: &mut HashSet<&'a str>) -> Option<()> {
    for stmt in body.iter().rev() {
        match stmt {
            Stmt::If(branch) => {
                // Trace the same later reads independently through each arm.
                let after = needed.clone();
                prepares(&branch.body, needed)?;
                needed.extend(inputs(&branch.test));
                for other in &branch.elif_else_clauses {
                    let mut path = after.clone();
                    prepares(&other.body, &mut path)?;
                    needed.extend(path);
                    if let Some(test) = &other.test {
                        needed.extend(inputs(test));
                    }
                }
                // Without an else, a path skips every assignment.
                if branch.elif_else_clauses.iter().all(|c| c.test.is_some()) {
                    needed.extend(after);
                }
            }
            Stmt::Assign(a) => {
                let [target] = a.targets.as_slice() else {
                    return None;
                };
                let targets = match target {
                    Expr::Tuple(t) => t.elts.as_slice(),
                    _ => std::slice::from_ref(target),
                };
                for target in targets {
                    if !needed.remove(target.as_name_expr()?.id.as_str()) {
                        return None;
                    }
                }
                needed.extend(inputs(&a.value));
            }
            Stmt::Continue(_) if body.len() == 1 => needed.clear(),
            _ => return None,
        }
    }
    Some(())
}

/// Find the terminal append even under a filter or a nested iteration.
/// A constructed item may be configured immediately before insertion.
fn contribution<'a>(body: &'a [Stmt], needed: &mut HashSet<&'a str>) -> Option<&'a str> {
    let (last, mut setup) = body.split_last()?;
    let list = match last {
        Stmt::For(step) if !step.is_async && step.orelse.is_empty() => {
            let list = contribution(&step.body, needed)?;
            if !needed.remove(step.target.as_name_expr()?.id.as_str()) {
                return None;
            }
            needed.extend(inputs(&step.iter));
            list
        }
        Stmt::If(guard) if guard.elif_else_clauses.is_empty() => {
            let list = contribution(&guard.body, needed)?;
            needed.extend(inputs(&guard.test));
            list
        }
        _ => {
            let (list, item) = append(last)?;
            needed.extend(inputs(item));
            if let [.., build, Stmt::Expr(configure)] = setup {
                let (name, Expr::Call(_)) = assignment(build)? else {
                    return None;
                };
                let call = configure.value.as_call_expr()?;
                if item.as_name_expr()?.id != name
                    || call.func.as_attribute_expr()?.value.as_name_expr()?.id != name
                    || call.arguments.is_empty()
                {
                    return None;
                }
                needed.extend(inputs(&configure.value));
                setup = &setup[..setup.len() - 1];
            }
            list
        }
    };
    prepares(setup, needed)?;
    Some(list)
}

fn feeds(step: &StmtFor) -> Option<&str> {
    let (key, value) = pair(&step.target)?;
    let mut needed = HashSet::new();
    let list = contribution(&step.body, &mut needed)?;
    if !needed.contains(key)
        || !needed.contains(value)
        || needed.contains(list)
        || step.body.len() < 2
        || !step.body.iter().any(Stmt::is_if_stmt)
        || any_over_body(&step.body, |expr| {
            expr.is_named_expr()
                || (changes_container(expr)
                    && expr
                        .as_call_expr()
                        .and_then(append_receiver)
                        .is_none_or(|n| n.id != list))
        })
    {
        return None;
    }
    Some(list)
}

pub(super) fn shared<'a>(
    body: &'a [Stmt],
    i: usize,
    first: &'a StmtFor,
    second: &'a StmtFor,
    syntax: &Syntax,
) -> Option<&'a str> {
    let list = feeds(first)?;
    let call = body.get(i + 2)?.as_assign_stmt()?.value.as_call_expr()?;
    // One initialization, one append in each loop, and one use by the
    // following consumer. No observing or rebinding the list in between.
    (feeds(second)? == list
        && first.iter.as_name_expr()?.id != second.iter.as_name_expr()?.id
        && syntax.lists.initialized_once(list)
        && syntax.mentions.get(list)?.len() == 4
        && body[..i].iter().any(
            |s| matches!(assignment(s), Some((n, Expr::List(l))) if n == list && l.elts.is_empty()),
        )
        && call
            .arguments
            .args
            .iter()
            .any(|arg| matches!(arg, Expr::Name(n) if n.id == list)))
    .then_some(list)
}

fn indexed<'a>(step: &'a StmtFor, barriers: &ScopeBarriers) -> Option<(&'a str, &'a str, &'a str)> {
    let call = step.iter.as_call_expr()?;
    let [Expr::Name(source)] = call.arguments.args.as_ref() else {
        return None;
    };
    let (index, value) = pair(&step.target)?;
    (!step.is_async
        && step.orelse.is_empty()
        && barriers.builtin(&call.func, "enumerate")
        && call.arguments.keywords.is_empty())
    .then_some((source.id.as_str(), index, value))
}

fn layout<'a>(body: &'a [Stmt], record: &str, item: &str) -> Option<(&'a ExprCall, Vec<&'a str>)> {
    let (init, writes) = body.split_first()?;
    let (name, Expr::Call(build)) = assignment(init)? else {
        return None;
    };
    if record != name
        || !build.arguments.is_empty()
        || !super::preserves(writes, &[record, item])
        || any_over_body(body, |e| e.is_named_expr() || changes_container(e))
    {
        return None;
    }
    let mut needed = HashSet::new();
    let mut fields = vec![];
    let mut key = false;
    for stmt in writes.iter().rev() {
        if let Stmt::Assign(a) = stmt {
            if let [Expr::Attribute(field)] = a.targets.as_slice() {
                if field.value.as_name_expr()?.id != record || fields.contains(&field.attr.as_str())
                {
                    return None;
                }
                key |= matches!(a.value.as_ref(), Expr::Name(n) if n.id == item);
                fields.push(field.attr.as_str());
                needed.extend(inputs(&a.value));
                continue;
            }
        }
        prepares(std::slice::from_ref(stmt), &mut needed)?;
    }
    (key && fields.len() > 1 && !needed.contains(record)).then_some((build, fields))
}

pub(super) fn aligned<'a>(
    before: &[Stmt],
    first: &'a StmtFor,
    between: &Stmt,
    second: &'a StmtFor,
    barriers: &ScopeBarriers,
) -> Option<(&'a str, &'a str)> {
    let (tail, fill) = first.body.split_last()?;
    let (list, record) = append(tail)?;
    let source = first.iter.as_name_expr()?.id.as_str();
    let init = before.last()?.as_assign_stmt()?;
    let [Expr::Attribute(field), Expr::Name(alias)] = init.targets.as_slice() else {
        return None;
    };
    let count = between.as_assign_stmt()?;
    let [Expr::Attribute(total)] = count.targets.as_slice() else {
        return None;
    };
    let measure = count.value.as_call_expr()?;
    let [Expr::Attribute(read)] = measure.arguments.args.as_ref() else {
        return None;
    };
    if alias.id != list
        || !init.value.as_list_expr()?.elts.is_empty()
        || !barriers.builtin(&measure.func, "len")
        || !measure.arguments.keywords.is_empty()
        || read.attr.as_str() != field.attr.as_str()
        || read.value.as_name_expr()?.id != field.value.as_name_expr()?.id
        || total.value.as_name_expr()?.id != field.value.as_name_expr()?.id
        || total.attr.as_str() == field.attr.as_str()
    {
        return None;
    }

    let (rows, position, row) = indexed(second, barriers)?;
    let [Stmt::For(columns)] = second.body.as_slice() else {
        return None;
    };
    let (keys, index, item) = indexed(columns, barriers)?;
    let (last, build) = columns.body.split_last()?;
    let store = last.as_assign_stmt()?;
    let [Expr::Subscript(slot)] = store.targets.as_slice() else {
        return None;
    };
    // The value has to go back into the very slot examined by the
    // conversion. No intervening assignment can replace the row or index.
    if rows == source
        || source != keys
        || slot.value.as_name_expr()?.id != row
        || slot.slice.as_name_expr()?.id != index
        || !build.iter().any(Stmt::is_if_stmt)
        || !super::preserves(build, &[row, position, index, item])
        || !any_over_body(build, |e| {
            matches!(e, Expr::Subscript(s) if s.ctx.is_load()
            && matches!(s.value.as_ref(), Expr::Name(n) if n.id == row)
            && matches!(s.slice.as_ref(), Expr::Name(n) if n.id == index))
        })
    {
        return None;
    }
    let (a, plain) = layout(
        fill,
        record.as_name_expr()?.id.as_str(),
        first.target.as_name_expr()?.id.as_str(),
    )?;
    let (b, populated) = layout(build, store.value.as_name_expr()?.id.as_str(), item)?;
    (plain == populated
        && ComparableExpr::from(a.func.as_ref()) == ComparableExpr::from(b.func.as_ref()))
    .then_some((list, rows))
}
