//! Repeated sections can print either an empty message or formatted rows.
//! Each helper owns one full choice. Separators remain between the calls.
use super::{
    assignment,
    mutation::writes,
    scope::{simple_target, Ownership, ScopeBarriers},
    sibling_split, whole_lines, Operation, Returns, Subject, Syntax,
};
use crate::functions::skip_docstring;
use ruff_python_ast::{
    helpers::{any_over_body, is_dotted_name},
    visitor::Visitor,
    Expr, Stmt, StmtFor, UnaryOp,
};
use ruff_text_size::Ranged;
use std::collections::HashSet;

fn printed<'a>(stmt: &'a Stmt, barriers: &ScopeBarriers) -> Option<&'a [Expr]> {
    let call = stmt.as_expr_stmt()?.value.as_call_expr()?;
    (barriers.builtin(&call.func, "print") && call.arguments.keywords.is_empty())
        .then_some(&call.arguments.args)
}

fn separator(stmt: &Stmt, barriers: &ScopeBarriers) -> bool {
    match printed(stmt, barriers) {
        Some([]) => true,
        Some([Expr::StringLiteral(text)]) => text.value.to_str().trim().is_empty(),
        _ => false,
    }
}

/// Only the row's own fields, method results and direct conversions
/// supply the format arguments. Keep every evaluation in the loop.
fn field(value: &Expr) -> Option<&str> {
    let owner = match value {
        Expr::Attribute(field) => field.value.as_ref(),
        Expr::Call(call) if call.arguments.is_empty() => {
            call.func.as_attribute_expr()?.value.as_ref()
        }
        Expr::Call(call) if call.arguments.keywords.is_empty() && is_dotted_name(&call.func) => {
            let [item] = call.arguments.args.as_ref() else {
                return None;
            };
            item
        }
        _ => value,
    };
    Some(owner.as_name_expr()?.id.as_str())
}

fn formatted(value: &Expr, target: &Expr, template: Option<&str>) -> Option<()> {
    let call = value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    let uses_template = match template {
        Some(name) => method.value.as_name_expr()?.id == name,
        None => method.value.is_string_literal_expr(),
    };
    if !uses_template
        || method.attr.as_str() != "format"
        || !simple_target(target)
        || call.arguments.keywords.iter().any(|kw| kw.arg.is_none())
    {
        return None;
    }
    let mut row = Syntax::default();
    row.visit_expr(target);
    let fields: HashSet<_> = call
        .arguments
        .iter_source_order()
        .map(|arg| field(arg.value()))
        .collect::<Option<_>>()?;
    (!fields.is_empty() && fields == row.bound && template.is_none_or(|t| !fields.contains(t)))
        .then_some(())
}

/// A key can select a field of the row or of a fixed item in that row.
fn local_key(expr: &Expr) -> Option<Ownership> {
    let key = expr.as_lambda_expr()?;
    let params = key.parameters.as_ref()?;
    let [param] = params.args.as_slice() else {
        return None;
    };
    let field = key.body.as_attribute_expr()?;
    let base = match field.value.as_ref() {
        Expr::Subscript(index) if index.slice.is_number_literal_expr() => index.value.as_ref(),
        value => value,
    };
    (params.len() == 1
        && param.default().is_none()
        && base.as_name_expr()?.id == param.name().as_str())
    .then_some(Ownership::Printed(key.range()))
}

fn rows(
    step: &StmtFor,
    source: &str,
    template: Option<&str>,
    barriers: &ScopeBarriers,
) -> Option<Ownership> {
    let [output] = step.body.as_slice() else {
        return None;
    };
    let [value] = printed(output, barriers)? else {
        return None;
    };
    if step.is_async || !step.orelse.is_empty() {
        return None;
    }
    let (iter, owner) = match step.iter.as_ref() {
        Expr::Call(sort) if barriers.builtin(&sort.func, "sorted") => {
            let [items] = sort.arguments.args.as_ref() else {
                return None;
            };
            match (items, sort.arguments.keywords.as_ref()) {
                (Expr::Generator(g), []) => {
                    let [clause] = g.generators.as_slice() else {
                        return None;
                    };
                    if clause.is_async
                        || !clause.ifs.is_empty()
                        || clause.iter.as_name_expr()?.id != source
                        || step.target.as_name_expr()?.id != value.as_name_expr()?.id
                    {
                        return None;
                    }
                    formatted(&g.elt, &clause.target, template)?;
                    return Some(Ownership::Printed(sort.range()));
                }
                (_, [kw]) if kw.arg.as_ref()?.as_str() == "key" => (items, local_key(&kw.value)?),
                (_, []) => (items, Ownership::Ordinary),
                _ => return None,
            }
        }
        items => (items, Ownership::Ordinary),
    };
    if iter.as_name_expr()?.id != source {
        return None;
    }
    formatted(value, &step.target, template)?;
    Some(owner)
}

fn section<'a>(stmt: &'a Stmt, barriers: &ScopeBarriers) -> Option<(Vec<&'a str>, Ownership)> {
    let branch = stmt.as_if_stmt()?;
    let [other] = branch.elif_else_clauses.as_slice() else {
        return None;
    };
    if other.test.is_some() {
        return None;
    }
    let (source, empty, populated) = match branch.test.as_ref() {
        Expr::UnaryOp(test) if test.op == UnaryOp::Not => {
            (test.operand.as_ref(), &branch.body, &other.body)
        }
        test => (test, &other.body, &branch.body),
    };
    let name = source.as_name_expr()?.id.as_str();
    let [heading, setup @ .., Stmt::For(step)] = populated.as_slice() else {
        return None;
    };
    if !empty
        .iter()
        .chain([heading])
        .all(|s| matches!(printed(s, barriers), Some([Expr::StringLiteral(_)])))
    {
        return None;
    }
    let mut inputs = vec![name];
    let template = match setup {
        [] => None,
        [select] => {
            let (target, Expr::If(choice)) = assignment(select)? else {
                return None;
            };
            if !choice.body.is_string_literal_expr() || !choice.orelse.is_string_literal_expr() {
                return None;
            }
            let flag = match choice.test.as_ref() {
                Expr::Attribute(attr) => attr.value.as_ref(),
                value => value,
            };
            inputs.push(flag.as_name_expr()?.id.as_str());
            Some(target)
        }
        _ => return None,
    };
    Some((inputs, rows(step, name, template, barriers)?))
}

pub(super) fn sections(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    let body = skip_docstring(body);
    if body.len() > 120 {
        return None;
    }
    let mut i = body
        .windows(3)
        .position(|w| matches!(w, [Stmt::If(_), sep, Stmt::If(_)] if separator(sep, barriers)))?;
    let statements = &subject.flow.blocks.first()?.statements;
    let mut sources = HashSet::new();
    let mut sections = vec![];
    let mut has_options_or_sort = false;
    loop {
        let stmt = &body[i];
        let (inputs, ownership) = section(stmt, barriers)?;
        has_options_or_sort |= inputs.len() > 1 || ownership != Ownership::Ordinary;
        let range = stmt.range();
        let split = sibling_split(subject, statements.get(i..=i)?, range)?;
        if !sources.insert(inputs[0])
            || inputs.len() != split.inputs.len()
            || !split.inputs.iter().all(|n| inputs.contains(&n.as_str()))
            || !split.updated.is_empty()
            || !split.outputs.is_empty()
            || !split.unset.is_empty()
            || split.returns != Returns::Never
            || split.raises
            || split.awaits
            || barriers.excludes_except(&split, ownership)
            || any_over_body(&body[i..=i], |expr| {
                writes(expr)
                    || matches!(expr, Expr::Name(n) if !n.ctx.is_load() && inputs.contains(&n.id.as_str()))
                    || matches!(expr, Expr::Call(c) if super::inputs(&c.func).any(|n| inputs.contains(&n)))
            })
            || syntax
                .recursive
                .iter()
                .any(|call| range.contains_range(*call))
        {
            return None;
        }
        let (start, end) = whole_lines(subject.source, range, newlines)?;
        sections.push(Operation {
            start,
            end,
            inputs: inputs.into_iter().map(str::to_owned).collect(),
            hidden: syntax.hidden(subject.flow, &split),
            print_section: true,
            ..Operation::default()
        });
        if !matches!(&body[i + 1..], [sep, Stmt::If(_), ..] if separator(sep, barriers)) {
            break;
        }
        i += 2;
    }
    // Two short, uniform lists of directly formatted rows already read
    // clearly without an extra call for each heading.
    has_options_or_sort.then_some(sections)
}
