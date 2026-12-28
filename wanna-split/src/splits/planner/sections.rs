//! A report section or classification loop can append to a caller-owned list.
//! Keep the list in the caller and make each append visible in the interface.
mod partition;

use super::{scope::ScopeBarriers, Candidate, Dataflow, Event, Split, Statement, Syntax, Uses};
use ruff_python_ast::{Expr, ExprCall, ExprName, Stmt};
use ruff_text_size::{Ranged, TextRange};
use std::collections::{HashMap, HashSet};

#[derive(Default)]
pub(super) struct Lists<'a> {
    literals: HashMap<&'a str, Vec<TextRange>>,
    declarations: HashMap<TextRange, &'a str>,
    sections: HashMap<TextRange, &'a [Stmt]>,
}

impl<'a> Lists<'a> {
    pub(super) fn initialized_once(&self, name: &str) -> bool {
        self.literals
            .get(name)
            .is_some_and(|writes| writes.len() == 1)
    }

    pub(super) fn record(&mut self, stmt: &'a Stmt) {
        let (target, value) = match stmt {
            Stmt::Assign(a) => {
                let [target] = a.targets.as_slice() else {
                    return;
                };
                (target, Some(a.value.as_ref()))
            }
            Stmt::AnnAssign(a) => (a.target.as_ref(), a.value.as_deref()),
            Stmt::If(branch) if branch.elif_else_clauses.is_empty() => {
                self.sections.insert(stmt.range(), &branch.body);
                return;
            }
            _ => return,
        };
        let Expr::Name(name) = target else { return };
        match value {
            Some(Expr::List(_)) => {
                self.literals
                    .entry(name.id.as_str())
                    .or_default()
                    .push(name.range());
            }
            None => {
                self.declarations.insert(stmt.range(), name.id.as_str());
            }
            _ => {}
        }
    }

    /// Every binding must be accounted for by a list literal. Dataflow
    /// includes imports, match captures and exception handlers, which
    /// don't appear as ordinary assignment targets in the AST.
    pub(super) fn retain_local_lists(&mut self, flow: &Dataflow) {
        if self.literals.is_empty() {
            return;
        }
        let mut writes = vec![0; flow.names.len()];
        for step in &flow.steps {
            if let Event::Write(id) = step.event {
                writes[id] += 1;
            }
        }
        for (id, count) in writes.into_iter().enumerate() {
            let name = flow.names[id].as_str();
            if flow.parameters.contains(id)
                || self.literals.get(name).is_some_and(|v| v.len() != count)
            {
                self.literals.remove(name);
            }
        }
    }
}

pub(super) fn append_receiver(call: &ExprCall) -> Option<&ExprName> {
    let Expr::Attribute(method) = call.func.as_ref() else {
        return None;
    };
    if method.attr.as_str() != "append"
        || call.arguments.args.len() != 1
        || !call.arguments.keywords.is_empty()
    {
        return None;
    }
    method.value.as_name_expr()
}

/// Every setup statement must supply the block that writes this section.
/// A variable annotation without a value belongs with the local it declares.
fn prepares_section(
    syntax: &Syntax,
    flow: &Dataflow,
    statements: &[&Statement],
    uses: &[Uses],
) -> bool {
    let Some((last, before)) = uses.split_last() else {
        return false;
    };
    let mut needed = last.touched.clone();
    for (stmt, usage) in statements.iter().zip(before).rev() {
        if let Some(name) = syntax.lists.declarations.get(&stmt.range) {
            if !needed.iter().any(|id| flow.names[id] == *name) {
                return false;
            }
        } else if usage.written.and(&needed).is_empty() && usage.changed.and(&needed).is_empty() {
            return false;
        }
        needed.extend(&usage.touched);
    }
    true
}

/// The section can return the collection it renders, or a value derived
/// from the same private collection. A store in the same branch is not
/// enough to connect a second result to the report.
fn section_heading(syntax: &Syntax, split: &Split, last: TextRange) -> Option<TextRange> {
    let [Stmt::Expr(header), setup @ .., Stmt::For(detail)] = *syntax.lists.sections.get(&last)?
    else {
        return None;
    };
    if let [result] = split.outputs.as_slice() {
        let reads = |name: &str, range: TextRange| {
            syntax
                .mentions
                .get(name)
                .is_some_and(|sites| sites.iter().any(|at| range.contains_range(*at)))
        };
        let iterates = |name: &str| reads(name, detail.iter.range());
        let from_data = |stmt: &Stmt| {
            if syntax.assignments.get(&stmt.range()).copied() != Some(result.as_str()) {
                return false;
            }
            split
                .moved
                .iter()
                .any(|local| iterates(local) && reads(local, stmt.range()))
        };
        if !iterates(result) && !setup.iter().any(from_data) {
            return None;
        }
    }
    Some(header.value.range())
}

pub(super) fn appends_to(
    body: &[Stmt],
    barriers: &ScopeBarriers,
    syntax: &Syntax,
    flow: &Dataflow,
    split: &Split,
    statements: &[&Statement],
    uses: &[Uses],
) -> Option<String> {
    let [list] = split.updated.as_slice() else {
        return None;
    };
    let last = statements.last()?;
    let list = list.as_str();
    let initializations = syntax.lists.literals.get(list)?;
    if statements.len() < 2 || !last.is_compound || split.outputs.len() > 1 {
        return None;
    }
    let input = |i: usize| split.inputs.contains(&flow.names[i]);
    for usage in uses {
        if !usage.deleted.is_empty()
            || usage.written.iter().any(input)
            || usage
                .changed
                .iter()
                .any(|i| input(i) && flow.names[i] != list)
        {
            return None;
        }
    }
    if syntax.loop_bodies.contains_key(&last.range) && !split.outputs.is_empty() {
        prepares_section(syntax, flow, statements, uses).then_some(())?;
        partition::classifies(body, barriers, syntax, split, list)?;
        return Some(list.to_owned());
    }
    // A section has a heading and details. Require a sibling append, a
    // loop writing detail, and no other access to the list in the range.
    let mut sibling = false;
    let heading = if syntax.loop_bodies.contains_key(&last.range) {
        let [header, _] = statements else { return None };
        if !uses[0].touched.without(&uses[1].touched).is_empty() {
            return None;
        }
        header.range
    } else {
        if !prepares_section(syntax, flow, statements, uses) {
            return None;
        }
        section_heading(syntax, split, last.range)?
    };
    let mut found_heading = false;
    let mut detail = false;
    let mut receivers = HashSet::new();
    for call in &syntax.discarded_calls {
        let receiver = append_receiver(call);
        if !split.range.contains_range(call.range()) {
            let span = split.range.cover(call.range());
            sibling |= receiver.is_some_and(|r| r.id == list)
                && !initializations.iter().any(|at| span.contains_range(*at));
            continue;
        }
        let receiver = receiver?;
        if receiver.id != list {
            // The section may also build its own intermediate collection.
            if !split
                .moved
                .iter()
                .chain(&split.outputs)
                .any(|n| n == receiver.id.as_str())
            {
                return None;
            }
            continue;
        }
        receivers.insert(receiver.range());
        if call.range() == heading {
            found_heading = true;
        } else if !last.range.contains_range(call.range()) {
            return None;
        } else if syntax
            .loop_bodies
            .values()
            .any(|body| last.range.contains_range(*body) && body.contains_range(call.range()))
        {
            detail = true;
        }
    }
    if !sibling
        || !detail
        || !found_heading
        || receivers.len() < 2
        || syntax
            .mentions
            .get(list)?
            .iter()
            .any(|at| split.range.contains_range(*at) && !receivers.contains(at))
    {
        return None;
    }
    Some(list.to_owned())
}

/// Prefer the operation with its setup over a helper just for the last
/// loop. Keep the report's initialization visible when later sections
/// continue appending to it. A builder for a complete list is still fine.
pub(super) fn keep_complete_sections(pool: &mut Vec<Candidate>) {
    let sections: Vec<_> = pool
        .iter()
        .filter_map(|c| c.op.appends_to.as_ref().map(|name| (name.clone(), c.range)))
        .collect();
    pool.retain(|c| {
        if let Some(list) = &c.op.appends_to {
            return !sections.iter().any(|(name, range)| {
                name == list && range.end() == c.range.end() && range.start() < c.range.start()
            });
        }
        !c.op.outputs.iter().any(|output| {
            sections
                .iter()
                .any(|(name, range)| name == output && c.range.contains_range(*range))
                && sections
                    .iter()
                    .any(|(name, range)| name == output && range.start() >= c.range.end())
        })
    });
}
