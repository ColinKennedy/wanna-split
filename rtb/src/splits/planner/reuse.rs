//! Recognize repeated operations at separate exits or matching write sites.
//! Only proven local roles may change spelling.
mod updates;
use super::{
    inputs, scope::ScopeBarriers, terminal_split, whole_lines, Operation, Returns, Subject, Syntax,
};
use ruff_python_ast::{
    comparable::ComparableStmt,
    name::Name,
    statement_visitor::{self, StatementVisitor},
    visitor::transformer::{self, Transformer},
    Expr, Stmt, StmtFor,
};
use ruff_text_size::{Ranged, TextRange};
use std::cell::Cell;
use std::collections::HashMap;
pub(super) use updates::record_updates;

#[derive(Default)]
struct Tails<'a>(Vec<&'a [Stmt]>);

impl<'a> StatementVisitor<'a> for Tails<'a> {
    fn visit_body(&mut self, body: &'a [Stmt]) {
        if let [.., Stmt::Assign(_), Stmt::For(_), Stmt::Return(_)] = body {
            self.0.push(&body[body.len() - 3..]);
        }
        statement_visitor::walk_body(self, body);
    }

    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if matches!(stmt, Stmt::If(_) | Stmt::For(_)) {
            statement_visitor::walk_stmt(self, stmt);
        }
    }
}

/// Role markers cannot collide with a Python identifier. Outside the
/// supplied source expression, attributes and keyword labels stay exact.
struct Roles<'a> {
    names: [&'a str; 3],
    /// An expansion takes this one source lookup as a call argument.
    source: Option<TextRange>,
    unsupported: Cell<bool>,
}

impl Transformer for Roles<'_> {
    fn visit_expr(&self, expr: &mut Expr) {
        if self.source == Some(expr.range()) {
            if let Expr::Attribute(field) = expr {
                *expr = field.value.as_ref().clone();
            }
        }
        match expr {
            Expr::Name(n) => {
                if let Some(index) = self.names.iter().position(|name| *name == n.id.as_str()) {
                    n.id = Name::new_static(["$input", "$result", "$item"][index]);
                }
            }
            // Expansion sites keep the same iteration names. Do not
            // rename a comprehension's own binding as an outside role.
            Expr::ListComp(list)
                if self.source.is_some()
                    && matches!(list.generators.as_slice(), [clause] if !clause.is_async
                    && matches!(&clause.target, Expr::Name(n) if !self.names.contains(&n.id.as_str()))) =>
            {
                transformer::walk_expr(self, expr);
            }
            Expr::Named(_)
            | Expr::ListComp(_)
            | Expr::SetComp(_)
            | Expr::DictComp(_)
            | Expr::Generator(_)
            | Expr::Lambda(_)
            | Expr::FString(_)
            | Expr::TString(_) => self.unsupported.set(true),
            _ => transformer::walk_expr(self, expr),
        }
    }
}

/// Require a transformed item, a filter and one conditional append.
fn collects(loop_: &StmtFor, item: &str, list: &str) -> Option<()> {
    let [steps @ .., Stmt::If(filter)] = loop_.body.as_slice() else {
        return None;
    };
    if loop_.is_async
        || !loop_.orelse.is_empty()
        || steps.is_empty()
        || !filter.elif_else_clauses.is_empty()
        || !inputs(&filter.test).any(|n| n == item)
    {
        return None;
    }
    for step in steps {
        let Stmt::Assign(assign) = step else {
            return None;
        };
        if !matches!(assign.targets.as_slice(), [Expr::Name(n)] if n.id == item)
            || assign.value.is_name_expr()
            || !inputs(&assign.value).any(|n| n == item)
        {
            return None;
        }
    }
    let [Stmt::Expr(action)] = filter.body.as_slice() else {
        return None;
    };
    let call = action.value.as_call_expr()?;
    let method = call.func.as_attribute_expr()?;
    (method.attr.as_str() == "append"
        && method.value.as_name_expr()?.id == list
        && call.arguments.keywords.is_empty()
        && matches!(call.arguments.args.as_ref(), [Expr::Name(n)] if n.id == item))
    .then_some(())
}

struct Site {
    normalized: Vec<Stmt>,
    range: TextRange,
    op: Operation,
}

fn site(
    body: &[Stmt],
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Site> {
    let [Stmt::Assign(init), Stmt::For(loop_), Stmt::Return(ret)] = body else {
        return None;
    };
    let [Expr::Name(target)] = init.targets.as_slice() else {
        return None;
    };
    let list = target.id.as_str();
    let item = loop_.target.as_name_expr()?.id.as_str();
    if !init.value.as_list_expr()?.elts.is_empty() || item == list {
        return None;
    }
    let result = match ret.value.as_deref()? {
        Expr::Name(n) if n.id == list => list.to_owned(),
        Expr::Call(c)
            if barriers.builtin(&c.func, "tuple")
                && c.arguments.keywords.is_empty()
                && matches!(c.arguments.args.as_ref(), [Expr::Name(n)] if n.id == list) =>
        {
            format!("tuple({list})")
        }
        _ => return None,
    };
    collects(loop_, item, list)?;
    let split = terminal_split(subject, body)?;
    let [input] = split.inputs.as_slice() else {
        return None;
    };
    if split.returns != Returns::Always
        || split.awaits
        || barriers.excludes(&split)
        || !split.outputs.is_empty()
        || !split.updated.is_empty()
        || !split.unset.is_empty()
        || split.moved.len() != 2
        || ![item, list]
            .iter()
            .all(|&name| split.moved.iter().any(|n| n == name))
        || !inputs(&loop_.iter).any(|name| name == input)
        || inputs(&loop_.iter).any(|name| name == item)
    {
        return None;
    }
    let range = split.range;
    let (start, end) = whole_lines(subject.source, range, newlines)?;
    let roles = Roles {
        names: [input, list, item],
        source: None,
        unsupported: Cell::new(false),
    };
    let mut normalized = body.to_vec();
    roles.visit_body(&mut normalized);
    if roles.unsupported.get() {
        return None;
    }
    let op = Operation {
        start,
        end,
        inputs: split.inputs,
        hidden: split.moved,
        returns: Some(result),
        reuse: Some(start),
        ..Operation::default()
    };
    Some(Site {
        normalized,
        range,
        op,
    })
}

/// Removing every binding while leaving an outside read could turn an
/// unbound local into a global lookup. An argument at another site, on
/// the other hand, has its own proven binding and stays in the caller.
fn group(sites: &[&Site], syntax: &Syntax, subject: &Subject) -> Option<Vec<Operation>> {
    let mut ops = Vec::new();
    for site in sites {
        let mut op = site.op.clone();
        op.reuse = Some(sites[0].op.start);
        op.hidden.retain(|name| {
            !sites.iter().any(|s| s.op.inputs.contains(name))
                && !subject
                    .flow
                    .parameters
                    .iter()
                    .any(|id| subject.flow.names[id] == *name)
        });
        for name in &op.hidden {
            if syntax
                .mentions
                .get(name.as_str())?
                .iter()
                .any(|at| !sites.iter().any(|s| s.range.contains_range(*at)))
            {
                return None;
            }
        }
        ops.push(op);
    }
    Some(ops)
}

pub(super) fn plan(
    body: &[Stmt],
    syntax: &Syntax,
    subject: &Subject,
    barriers: &ScopeBarriers,
    newlines: &[usize],
) -> Option<Vec<Operation>> {
    if !syntax.recursive.is_empty() {
        return None;
    }
    let mut tails = Tails::default();
    statement_visitor::walk_body(&mut tails, body);
    // Bound the number of full suffix traces and cloned trees.
    if !(2..=16).contains(&tails.0.len()) {
        return None;
    }
    tails.0.sort_by_key(|tail| tail[0].start());
    let sites: Vec<_> = tails
        .0
        .into_iter()
        .filter_map(|tail| site(tail, subject, barriers, newlines))
        .collect();
    let mut groups = HashMap::<_, Vec<_>>::new();
    for site in &sites {
        let key: Vec<_> = site.normalized.iter().map(ComparableStmt::from).collect();
        groups.entry(key).or_default().push(site);
    }
    groups
        .into_values()
        .filter(|copies| copies.len() >= 2)
        .filter_map(|copies| group(&copies, syntax, subject))
        .min_by_key(|ops| ops[0].start)
}
