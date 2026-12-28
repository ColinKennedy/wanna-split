//! A helper can own a terminal rewrite when the local function, its
//! captured alias and every eager use move together.
use super::{assignment, mutation::has_write, Dataflow, Event, OwnedClosure, Split, Syntax};
use ruff_python_ast::{Expr, Stmt, StmtFunctionDef};
use ruff_text_size::Ranged;
use std::collections::HashSet;

/// Moving a closure into a factory turns late reads of the caller's locals
/// into reads of arguments. Only permit a single, stable binding per capture.
pub(super) fn stable(flow: &Dataflow, name: &str) -> bool {
    let Some(id) = flow.names.iter().position(|n| n == name) else {
        return false;
    };
    if flow.shared.contains(id) || flow.entangled.contains(id) {
        return false;
    }
    let mut writes = usize::from(flow.parameters.contains(id));
    for step in &flow.steps {
        match step.event {
            Event::Write(i) if i == id => writes += 1,
            Event::Delete(i) | Event::Expire(i) if i == id => return false,
            _ => {}
        }
    }
    writes == 1
}

/// Select the original callable or a wrapper that transforms exactly one
/// argument and forwards it. No local other than the two inputs may escape.
pub(super) fn adapter(body: &[Stmt], flow: &Dataflow, split: &Split) -> Option<OwnedClosure> {
    let [output] = split.outputs.as_slice() else {
        return None;
    };
    let [nested] = split.moved.as_slice() else {
        return None;
    };
    if split.inputs.len() != 2 || !split.updated.is_empty() {
        return None;
    }
    let start = body.partition_point(|s| s.start() < split.range.start());
    let [original, Stmt::If(choice), ..] = &body[start..] else {
        return None;
    };
    if original.start() != split.range.start()
        || choice.end() != split.range.end()
        || !choice.elif_else_clauses.is_empty()
        || has_write(&choice.test)
    {
        return None;
    }
    let [Stmt::FunctionDef(def), replace] = choice.body.as_slice() else {
        return None;
    };
    let (target, Expr::Name(default)) = assignment(original)? else {
        return None;
    };
    let (result, Expr::Name(wrapper)) = assignment(replace)? else {
        return None;
    };
    let [param] = def.parameters.args.as_slice() else {
        return None;
    };
    let item = param.name().as_str();
    let policy = split
        .inputs
        .iter()
        .find(|n| n.as_str() != default.id.as_str())?;
    let [stmt] = def.body.as_slice() else {
        return None;
    };
    let invoke = match stmt {
        Stmt::Expr(s) => s.value.as_call_expr()?,
        Stmt::Return(s) => s.value.as_ref()?.as_call_expr()?,
        _ => return None,
    };
    let [Expr::Call(map)] = invoke.arguments.args.as_ref() else {
        return None;
    };
    let [Expr::Name(value), Expr::Name(option)] = map.arguments.args.as_ref() else {
        return None;
    };
    let local = |name: &str| {
        flow.names.iter().position(|n| n == name).is_some_and(|i| {
            flow.parameters.contains(i)
                || flow.shared.contains(i)
                || flow
                    .steps
                    .iter()
                    .any(|s| matches!(s.event, Event::Write(id) if id == i))
        })
    };
    let annotation = |expr: &Expr| {
        expr.is_none_literal_expr() || matches!(expr, Expr::Name(name) if !local(name.id.as_str()))
    };
    if target != output
        || result != output
        || def.name.as_str() != nested
        || wrapper.id.as_str() != nested
        || def.is_async
        || def.type_params.is_some()
        || !def.decorator_list.is_empty()
        || def.parameters.len() != 1
        || param.default().is_some()
        || param.annotation().is_some_and(|a| !annotation(a))
        || def.returns.as_deref().is_some_and(|a| !annotation(a))
        || !invoke.arguments.keywords.is_empty()
        || !map.arguments.keywords.is_empty()
        || invoke.func.as_name_expr()?.id != default.id
        || value.id.as_str() != item
        || option.id.as_str() != policy
        || local(map.func.as_name_expr()?.id.as_str())
        || !split.inputs.iter().any(|n| n == default.id.as_str())
        || !super::inputs(&choice.test).any(|n| n == policy)
        || !split.inputs.iter().all(|n| n != item && stable(flow, n))
        || !stable(flow, nested)
        || flow.steps.iter().any(|step| {
            matches!(&step.event,Event::Capture(ids)
            if ids.iter().any(|i| flow.names[i]==*nested))
        })
    {
        return None;
    }
    Some(OwnedClosure {
        name: nested.clone(),
        captures: split.inputs.clone(),
    })
}

fn field<'a>(expr: &'a Expr, owner: &str) -> Option<&'a str> {
    let attr = expr.as_attribute_expr()?;
    (attr.value.as_name_expr()?.id == owner).then_some(attr.attr.as_str())
}

fn names(target: &Expr) -> Option<HashSet<&str>> {
    let items = match target {
        Expr::Tuple(tuple) => tuple.elts.as_slice(),
        _ => std::slice::from_ref(target),
    };
    let mut names = HashSet::new();
    for item in items {
        if !names.insert(item.as_name_expr()?.id.as_str()) {
            return None;
        }
    }
    Some(names)
}

fn local_value(expr: &Expr, allowed: &HashSet<&str>) -> bool {
    match expr {
        Expr::Name(name) => allowed.contains(name.id.as_str()),
        Expr::Attribute(attr) => local_value(&attr.value, allowed),
        _ => false,
    }
}

/// Only a lookup, an optional record of its result and a return. In
/// particular the saved alias cannot be rebound or returned as a value.
fn resolver<'a>(
    function: &'a StmtFunctionDef,
    owner: &str,
    alias: &str,
    reserved: &[&str],
) -> Option<&'a str> {
    let params = &function.parameters;
    let annotation =
        |value: &Expr| matches!(value, Expr::Name(n) if !reserved.contains(&n.id.as_str()));
    if function.is_async
        || !function.decorator_list.is_empty()
        || function.type_params.is_some()
        || params.args.len() != params.len()
        || params.args.is_empty()
        || function.returns.as_deref().is_some_and(|e| !annotation(e))
    {
        return None;
    }
    let mut allowed = HashSet::new();
    for arg in &params.args {
        let name = arg.name().as_str();
        if reserved.contains(&name)
            || arg.default().is_some()
            || arg.annotation().is_some_and(|e| !annotation(e))
        {
            return None;
        }
        allowed.insert(name);
    }
    let [Stmt::Assign(bind), Stmt::If(branch), Stmt::Return(ret)] = function.body.as_slice() else {
        return None;
    };
    let [target] = bind.targets.as_slice() else {
        return None;
    };
    let result = names(target)?;
    let lookup = bind.value.as_call_expr()?;
    let callee = lookup.func.as_name_expr()?.id.as_str();
    let [input, Expr::Name(table)] = lookup.arguments.args.as_ref() else {
        return None;
    };
    if !lookup.arguments.keywords.is_empty()
        || table.id != alias
        || !local_value(input, &allowed)
        || reserved.contains(&callee)
        || allowed.contains(callee)
        || result.contains(callee)
        || !result.is_disjoint(&allowed)
        || result.iter().any(|n| reserved.contains(n))
        || !result.contains(ret.value.as_ref()?.as_name_expr()?.id.as_str())
        || !branch.elif_else_clauses.is_empty()
    {
        return None;
    }
    allowed.extend(&result);
    let test = match branch.test.as_ref() {
        Expr::Compare(cmp) if matches!(cmp.comparators.as_ref(), [value] if value.is_literal_expr()) => {
            &cmp.left
        }
        _ => &branch.test,
    };
    let [Stmt::Expr(record)] = branch.body.as_slice() else {
        return None;
    };
    let call = record.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let [payload] = call.arguments.args.as_ref() else {
        return None;
    };
    let stored = names(payload)?;
    (local_value(test, &result)
        && method.attr.as_str() == "append"
        && call.arguments.keywords.is_empty()
        && stored.is_subset(&allowed)
        && !stored.is_disjoint(&result))
    .then_some(field(&method.value, owner)?)
}

/// A comprehension can use a rewritten value directly, in a tuple or
/// as an argument to a constructor. A bare callback is never a value.
fn calls(
    expr: &Expr,
    locals: &HashSet<&str>,
    function: &StmtFunctionDef,
    reserved: &[&str],
) -> Option<usize> {
    let visit = |e| calls(e, locals, function, reserved);
    match expr {
        Expr::Tuple(tuple) => tuple.elts.iter().map(visit).sum(),
        Expr::If(choice)
            if local_value(&choice.test, locals) && choice.orelse.is_none_literal_expr() =>
        {
            visit(&choice.body)
        }
        Expr::Call(call) => {
            let callee = call.func.as_name_expr()?.id.as_str();
            let args = &call.arguments;
            if callee == function.name.as_str() {
                return (args.args.len() == function.parameters.len()
                    && args.keywords.is_empty()
                    && args.args.iter().all(|a| local_value(a, locals)))
                .then_some(1);
            }
            if reserved.contains(&callee)
                || locals.contains(callee)
                || args.keywords.iter().any(|k| k.arg.is_none())
            {
                return None;
            }
            let count: usize = args
                .args
                .iter()
                .chain(args.keywords.iter().map(|k| &k.value))
                .map(visit)
                .sum::<Option<_>>()?;
            (count > 0).then_some(count)
        }
        _ if local_value(expr, locals) => Some(0),
        _ => None,
    }
}

fn rewritten_field<'a>(
    stmt: &'a Stmt,
    receiver: &str,
    function: &StmtFunctionDef,
    private: &[&str],
) -> Option<&'a str> {
    let assign = stmt.as_assign_stmt()?;
    let ([target], Expr::ListComp(list)) = (assign.targets.as_slice(), assign.value.as_ref())
    else {
        return None;
    };
    let [clause] = list.generators.as_slice() else {
        return None;
    };
    let locals = names(&clause.target)?;
    let name = field(target, receiver)?;
    if clause.is_async
        || !clause.ifs.is_empty()
        || locals.iter().any(|n| private.contains(n))
        || name != field(&clause.iter, receiver)?
    {
        return None;
    }
    (calls(&list.elt, &locals, function, private)? > 0).then_some(name)
}

pub(super) fn owned(
    body: &[Stmt],
    syntax: &Syntax,
    flow: &Dataflow,
    split: &Split,
) -> Option<OwnedClosure> {
    let [owner] = split.inputs.as_slice() else {
        return None;
    };
    let [.., init, Stmt::FunctionDef(function), first, Stmt::For(step)] = body else {
        return None;
    };
    if !split.outputs.is_empty()
        || init.start() != split.range.start()
        || step.end() != split.range.end()
        || !step.orelse.is_empty()
        || step.is_async
    {
        return None;
    }
    let (alias, source) = assignment(init)?;
    let table = field(source, owner)?;
    let item = step.target.as_name_expr()?.id.as_str();
    let callback = function.name.as_str();
    // A definition or import can bind a name without an Expr::Name store.
    let writes = |name: &str| {
        flow.steps
            .iter()
            .filter(|s| matches!(s.event, Event::Write(i) if flow.names[i] == name))
            .count()
    };
    for name in [alias, callback, item] {
        if !split.moved.iter().any(|n| n == name)
            || !syntax.confined(name, split.range)
            || writes(name) != 1
        {
            return None;
        }
    }
    if !flow.parameters.iter().any(|i| flow.names[i] == *owner)
        || writes(owner) != 0
        || syntax.mentions.get(alias)?.len() != 1
    {
        return None;
    }
    let reserved = [owner.as_str(), alias, callback, item];
    let log = resolver(function, owner, alias, &reserved)?;
    let members = match step.iter.as_ref() {
        Expr::Call(call) if call.arguments.is_empty() => {
            let method = call.func.as_attribute_expr()?;
            if method.attr.as_str() != "values" {
                return None;
            }
            method.value.as_ref()
        }
        value => value,
    };
    let children = field(members, owner)?;
    let [second] = step.body.as_slice() else {
        return None;
    };
    let direct = rewritten_field(first, owner, function, &reserved)?;
    rewritten_field(second, item, function, &reserved)?;
    // Do not classify a rewrite of the lookup table, log or iterable
    // itself as an independent consumer of the closure.
    if HashSet::from([table, log, children, direct]).len() != 4 {
        return None;
    }
    let mut captures = vec![owner.clone(), alias.to_owned()];
    captures.sort();
    Some(OwnedClosure {
        name: callback.to_owned(),
        captures,
    })
}
