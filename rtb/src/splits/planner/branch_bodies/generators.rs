//! A shared lookup fills two optional arguments before separate loops
//! generate results. Keep the lookup conditional and every loop lazy.
use super::super::scope::Scopes;
use super::{alternatives, assignment, inputs, operation, reads, Operation, Subject, Syntax};
use crate::{
    dataflow::{has_assignment, trace},
    functions::skip_docstring,
};
use ruff_python_ast::{BoolOp, CmpOp, Expr, Stmt, StmtFunctionDef, StmtIf};
use std::collections::HashSet;

fn missing(test: &Expr) -> Option<&str> {
    let comparison = test.as_compare_expr()?;
    (comparison.ops.as_ref() == [CmpOp::Is]
        && matches!(comparison.comparators.as_ref(), [Expr::NoneLiteral(_)]))
    .then_some(comparison.left.as_name_expr()?.id.as_str())
}

/// Only local computations and nested choices can accompany the loops.
/// Every loop yields a value using its current item. Standalone yields
/// discard any value sent by a consumer.
fn yields(body: &[Stmt], protected: &[&str], item: Option<&str>) -> Option<usize> {
    let mut count = 0;
    for stmt in body {
        match stmt {
            Stmt::Expr(statement) => {
                let value = statement.value.as_yield_expr()?.value.as_deref()?;
                if !reads(value, item?) {
                    return None;
                }
                count += 1;
            }
            Stmt::For(step) => {
                let name = step.target.as_name_expr()?.id.as_str();
                let inner = yields(&step.body, protected, Some(name))?;
                if inner == 0
                    || step.is_async
                    || !step.orelse.is_empty()
                    || protected.contains(&name)
                    || has_assignment(&step.iter)
                {
                    return None;
                }
                count += inner;
            }
            Stmt::If(branch) => {
                for suite in alternatives(branch)? {
                    count += yields(suite, protected, item)?;
                }
            }
            _ => {
                let (name, value) = assignment(stmt)?;
                if protected.contains(&name) || has_assignment(value) {
                    return None;
                }
            }
        }
    }
    Some(count)
}

/// Both parameters are needed even when just one is missing. Each gets
/// its own default from a different part of the same unpacked result.
fn defaults(branch: &StmtIf) -> Option<[&str; 2]> {
    let test = branch.test.as_bool_op_expr()?;
    let [a, b] = test.values.as_slice() else {
        return None;
    };
    let names = [missing(a)?, missing(b)?];
    let [Stmt::Assign(lookup), Stmt::If(first), Stmt::If(second)] = branch.body.as_slice() else {
        return None;
    };
    let [Expr::Tuple(parts)] = lookup.targets.as_slice() else {
        return None;
    };
    if test.op != BoolOp::Or
        || names[0] == names[1]
        || !branch.elif_else_clauses.is_empty()
        || !lookup.value.is_call_expr()
        || has_assignment(&lookup.value)
    {
        return None;
    }
    let mut fields = HashSet::new();
    for part in &parts.elts {
        let field = part.as_name_expr()?.id.as_str();
        if names.contains(&field) || !fields.insert(field) {
            return None;
        }
    }
    let mut used = HashSet::new();
    for (i, guard) in [first, second].into_iter().enumerate() {
        let (name, value) = assignment(guard.body.first()?)?;
        let mut sources = inputs(value).filter(|n| fields.contains(n));
        if name != names[i]
            || missing(&guard.test)? != name
            || !guard.elif_else_clauses.is_empty()
            || yields(&guard.body, &[names[1 - i]], None)? != 0
            || !used.insert(sources.next()?)
            || sources.next().is_some()
        {
            return None;
        }
    }
    Some(names)
}

pub(in crate::splits::planner) fn plan(
    function: &StmtFunctionDef,
    syntax: &Syntax,
    scopes: &Scopes,
    source: &str,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    let [Stmt::If(setup), streams @ ..] = skip_docstring(&function.body) else {
        return None;
    };
    if function.is_async
        || streams.len() < 2
        || function.body.len() > 120
        || !syntax.recursive.is_empty()
    {
        return None;
    }
    let pair = defaults(setup)?;
    let mut branches = vec![setup];
    for stream in streams {
        let branch = stream.as_if_stmt()?;
        if !branch.elif_else_clauses.is_empty()
            || !branch.test.is_compare_expr()
            || !pair.iter().any(|n| reads(&branch.test, n))
            || yields(&branch.body, &pair, None)? == 0
        {
            return None;
        }
        branches.push(branch);
    }

    // Only these complete suites can replace their standalone yields with
    // delegation. The ordinary planner never sees this private trace.
    let mut flow = trace(function);
    flow.anchors.retain(|a| !syntax.yields.contains(&a.offset));
    let barriers = scopes.barriers(function, &flow, syntax);
    let mut subject = Subject::new(source, &flow, &[]);
    subject.planning = true;
    let mut plan = Vec::new();
    for (index, branch) in branches.into_iter().enumerate() {
        let mut op = operation(&branch.body, &subject, &barriers, newlines)?;
        if op.inputs[0] != pair[0] {
            op.inputs.swap(0, 1);
            op.outputs.reverse();
        }
        if op.returns_or_none || op.inputs != pair {
            return None;
        }
        match index {
            0 if op.outputs == op.inputs => {}
            0 => return None,
            _ if op.outputs.is_empty() => op.yield_from = true,
            _ => return None,
        }
        plan.push(op);
    }
    Some(plan)
}
