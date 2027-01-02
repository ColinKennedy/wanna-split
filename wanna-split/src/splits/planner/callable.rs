//! Two alternative closures are selected and returned by the caller.
//! Between those steps one operation fills the same fields in both arms.
use super::{
    assignment, inputs, mutation::changes_container, scope::ScopeBarriers, Returns, Split,
};
use ruff_python_ast::{helpers::any_over_body, Expr, ExprAttribute, Stmt, StmtIf, UnaryOp};
use ruff_text_size::Ranged;
use std::collections::HashSet;

fn fallback(branch: &StmtIf) -> Option<&[Stmt]> {
    let [other] = branch.elif_else_clauses.as_slice() else {
        return None;
    };
    other.test.is_none().then_some(&other.body)
}

fn closure<'a>(body: &'a [Stmt], source: &str) -> Option<&'a str> {
    let [Stmt::FunctionDef(f)] = body else {
        return None;
    };
    (!f.is_async
        && f.decorator_list.is_empty()
        && f.type_params.is_none()
        && !f.parameters.iter().any(|p| p.name().as_str() == source)
        && f.body.iter().any(|s| {
            matches!(s, Stmt::For(step)
            if matches!(step.iter.as_ref(), Expr::Name(n) if n.id == source))
        }))
    .then_some(f.name.as_str())
}

/// Check for `if flag: return Wrapper(owner)`.
fn wraps(wrap: &StmtIf, flag: &str, owner: &str) -> bool {
    let is_name = |expr: &Expr, name: &str| matches!(expr, Expr::Name(it) if it.id == name);
    let [Stmt::Return(exit)] = wrap.body.as_slice() else {
        return false;
    };
    let Some(Expr::Call(call)) = exit.value.as_deref() else {
        return false;
    };
    is_name(&wrap.test, flag)
        && wrap.elif_else_clauses.is_empty()
        && matches!(call.arguments.args.as_ref(), [only] if is_name(only, owner))
}

pub(super) fn configuration<'a>(
    body: &'a [Stmt],
    split: &Split,
    hidden: &[String],
    barriers: &ScopeBarriers,
) -> Option<&'a str> {
    let (Stmt::Return(ret), work) = body.split_last()? else {
        return None;
    };
    // The caller may wrap the result before it returns it.
    let (work, wrap) = match work {
        [before @ .., Stmt::If(wrap)] if wrap.range() != split.range => (before, Some(wrap)),
        _ => (work, None),
    };
    let [.., selector, Stmt::If(choice), Stmt::If(fields)] = work else {
        return None;
    };
    if fields.range() != split.range
        || split.returns != Returns::Never
        || split.raises
        || split.inputs.len() != 2
        || !split.outputs.is_empty()
        || split.moved != hidden
    {
        return None;
    }
    let (flag, test) = assignment(selector)?;
    let source = barriers.selected_source(test)?;
    let owner = closure(&choice.body, source)?;
    if wrap.is_some_and(|wrap| !wraps(wrap, flag, owner)) {
        return None;
    }
    let Expr::UnaryOp(empty) = fields.test.as_ref() else {
        return None;
    };
    if owner == flag
        || source == flag
        || source == owner
        || choice.test.as_name_expr()?.id != flag
        || closure(fallback(choice)?, source)? != owner
        || ret.value.as_deref()?.as_name_expr()?.id != owner
        || empty.op != UnaryOp::Not
        || empty.operand.as_name_expr()?.id != source
        || !split.inputs.iter().any(|n| n == source)
        || !split.inputs.iter().any(|n| n == owner)
        || split.updated != [owner]
    {
        return None;
    }

    let (mapping, keys) = defaults(&fields.body, split)?;
    if mapping.value.as_name_expr()?.id != owner {
        return None;
    }
    inferred(fallback(fields)?, source, mapping, keys, hidden)?;
    Some(owner)
}

/// The empty case creates one default, shared by all of the keys.
fn defaults<'a>(body: &'a [Stmt], split: &Split) -> Option<(&'a ExprAttribute, HashSet<&'a str>)> {
    let [init, Stmt::Expr(update)] = body else {
        return None;
    };
    let (default, Expr::Call(factory)) = assignment(init)? else {
        return None;
    };
    let call = update.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let mapping = method.value.as_attribute_expr()?;
    let [Expr::Dict(defaults)] = call.arguments.args.as_ref() else {
        return None;
    };
    let constructor = factory.func.as_name_expr()?.id.as_str();
    if !init.is_assign_stmt()
        || !split.moved.iter().any(|n| n == default)
        || split.inputs.iter().any(|n| n == constructor)
        || !factory.arguments.keywords.is_empty()
        || !factory.arguments.args.iter().all(Expr::is_literal_expr)
        || method.attr.as_str() != "update"
        || !call.arguments.keywords.is_empty()
        || defaults.items.len() < 2
    {
        return None;
    }
    let mut keys = HashSet::new();
    for item in &defaults.items {
        let key = item.key.as_ref()?.as_string_literal_expr()?.value.to_str();
        if item.value.as_name_expr()?.id != default || !keys.insert(key) {
            return None;
        }
    }
    Some((mapping, keys))
}

/// Every calculation feeds a guarded assignment to one of the default
/// keys. A guard may also adapt an intermediate before it is consumed.
fn inferred(
    body: &[Stmt],
    source: &str,
    mapping: &ExprAttribute,
    mut keys: HashSet<&str>,
    hidden: &[String],
) -> Option<()> {
    if any_over_body(body, |e| e.is_named_expr() || changes_container(e)) {
        return None;
    }
    let owner = mapping.value.as_name_expr()?.id.as_str();
    let mut derived = HashSet::from([source]);
    let mut pending = HashSet::new();
    for stmt in body {
        if stmt.is_assign_stmt() {
            let (name, value) = assignment(stmt)?;
            let mut linked = false;
            for read in inputs(value) {
                if read == owner {
                    return None;
                }
                linked |= derived.contains(read);
                pending.remove(read);
            }
            if !linked || !hidden.iter().any(|n| n == name) || !derived.insert(name) {
                return None;
            }
            pending.insert(name);
            continue;
        }
        let guard = stmt.as_if_stmt()?;
        let [Stmt::Assign(write)] = guard.body.as_slice() else {
            return None;
        };
        if !guard.elif_else_clauses.is_empty() || inputs(&guard.test).any(|n| n == owner) {
            return None;
        }
        match write.targets.as_slice() {
            [Expr::Name(name)]
                if pending.contains(name.id.as_str())
                    && inputs(&guard.test).any(|n| n == name.id)
                    && write.value.as_attribute_expr()?.value.as_name_expr()?.id == name.id => {}
            [Expr::Subscript(field)] => {
                let key = field.slice.as_string_literal_expr()?.value.to_str();
                let value = write.value.as_name_expr()?.id.as_str();
                let target = field.value.as_attribute_expr()?;
                if target.attr.as_str() != mapping.attr.as_str()
                    || target.value.as_name_expr()?.id != owner
                    || guard.test.as_name_expr()?.id != value
                    || !pending.remove(value)
                    || !keys.remove(key)
                {
                    return None;
                }
            }
            _ => return None,
        }
    }
    (keys.is_empty() && pending.is_empty()).then_some(())
}
