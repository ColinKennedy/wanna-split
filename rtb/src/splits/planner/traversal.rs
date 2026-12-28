//! A traversal can return a history, a last item and the next position.
//! Seeing three writes in one loop does not establish that relationship.
use super::{scope::simple_target, sections::append_receiver, Dataflow, Split, Syntax, Uses};
use crate::dataflow::has_assignment;
use ruff_python_ast::{visitor::Visitor, Expr, ExprCall, Stmt};
use ruff_text_size::Ranged;
use std::collections::HashSet;

fn assignment(stmt: &Stmt) -> Option<(&str, &Expr)> {
    let (target, value) = match stmt {
        Stmt::Assign(a) if a.targets.len() == 1 => (&a.targets[0], a.value.as_ref()),
        Stmt::AnnAssign(a) => (a.target.as_ref(), a.value.as_deref()?),
        _ => return None,
    };
    Some((target.as_name_expr()?.id.as_str(), value))
}

/// A comprehension variable with the same spelling is not evidence.
fn inputs(value: &Expr) -> impl Iterator<Item = &str> {
    let mut syntax = Syntax::default();
    syntax.visit_expr(value);
    syntax
        .mentions
        .into_keys()
        .filter(move |&n| !syntax.bound.contains(n))
}

fn reads(value: &Expr, names: &HashSet<&str>) -> bool {
    inputs(value).any(|name| names.contains(name))
}

// Keep alternatives separate so a lookup on one branch cannot supply
// evidence for an unrelated assignment on another. Stop at a small number
// of paths, even for a sequence of independent branches.
const MAX_PATHS: usize = 16;
type Path<'a> = Vec<&'a Stmt>;

fn continuing_paths(body: &[Stmt]) -> Option<Vec<Path<'_>>> {
    let mut paths = vec![Vec::new()];
    for stmt in body {
        match stmt {
            Stmt::Raise(_) => return Some(Vec::new()),
            Stmt::If(branch) => {
                if has_assignment(&branch.test) {
                    return None;
                }
                let mut choices = continuing_paths(&branch.body)?;
                for clause in &branch.elif_else_clauses {
                    if clause.test.as_ref().is_some_and(has_assignment) {
                        return None;
                    }
                    choices.extend(continuing_paths(&clause.body)?);
                    if choices.len() > MAX_PATHS {
                        return None;
                    }
                }
                if branch
                    .elif_else_clauses
                    .last()
                    .is_none_or(|c| c.test.is_some())
                {
                    choices.push(Vec::new());
                }
                if paths.len() * choices.len() > MAX_PATHS {
                    return None;
                }
                paths = paths
                    .iter()
                    .flat_map(|prefix| {
                        choices
                            .iter()
                            .map(move |suffix| [prefix.as_slice(), suffix.as_slice()].concat())
                    })
                    .collect();
            }
            _ => {
                let value = match stmt {
                    Stmt::Expr(s) => &s.value,
                    _ => assignment(stmt)?.1,
                };
                if has_assignment(value) {
                    return None;
                }
                for path in &mut paths {
                    path.push(stmt);
                }
            }
        }
    }
    Some(paths)
}

struct Walk<'a> {
    history: &'a str,
    position: &'a str,
    last: &'a str,
    item: &'a str,
}

impl<'a> Walk<'a> {
    /// Work back from the item to the values that produced it. Every
    /// assignment must earn its place, even if its name gets reused.
    fn lookup_inputs(&self, lookup: &[&'a Stmt]) -> Option<HashSet<&'a str>> {
        let mut needed = HashSet::from([self.item]);
        for stmt in lookup.iter().rev() {
            let (name, value) = assignment(stmt)?;
            if [self.history, self.last, self.position].contains(&name) || !needed.remove(name) {
                return None;
            }
            needed.extend(inputs(value));
        }
        Some(needed)
    }

    /// Every continuing path records the same item. A leaf can leave
    /// the position unchanged, and the first lookup can start at a root.
    fn connected(&self, target: &HashSet<&str>, paths: &[Path<'a>]) -> bool {
        let mut uses_position = false;
        let mut advances = false;

        for path in paths {
            let Some(producer) = path
                .iter()
                .position(|s| assignment(s).is_some_and(|(name, _)| name == self.item))
            else {
                return false;
            };
            let (lookup, updates) = path.split_at(producer + 1);
            let Some(inputs) = self.lookup_inputs(lookup) else {
                return false;
            };
            if inputs.is_disjoint(target) {
                return false;
            }
            uses_position |= inputs.contains(self.position);
            let Some(moved) = self.updates(updates) else {
                return false;
            };
            advances |= moved;
        }
        uses_position && advances
    }

    /// Check only the values being stored. For example, testing the
    /// matched item before appending an unrelated value is insufficient.
    fn updates(&self, path: &[&'a Stmt]) -> Option<bool> {
        let mut derived = HashSet::from([self.item]);
        let mut saved = false;
        let mut appended = false;
        let mut advanced = false;
        for (index, stmt) in path.iter().enumerate() {
            if let Some((name, value)) = assignment(stmt) {
                if [self.item, self.history].contains(&name) || !reads(value, &derived) {
                    return None;
                }
                derived.insert(name);
                saved |= name == self.last;
                advanced |= name == self.position;
                continue;
            }
            let call = stmt.as_expr_stmt()?.value.as_call_expr()?;
            if append_receiver(call).is_some_and(|receiver| receiver.id == self.history) {
                if !reads(&call.arguments.args[0], &derived) {
                    return None;
                }
                appended = true;
            } else if !self.prepares_position(call, path.get(index + 1)?, &derived) {
                return None;
            }
        }
        (saved && appended).then_some(advanced)
    }

    /// A callback such as child.aboutToShow.emit() can populate the
    /// object just before it becomes the position for the next step.
    fn prepares_position(&self, call: &ExprCall, next: &Stmt, derived: &HashSet<&str>) -> bool {
        let Some((name, Expr::Name(child))) = assignment(next) else {
            return false;
        };
        let Some(method) = call.func.as_attribute_expr() else {
            return false;
        };
        let mut receiver = method.value.as_ref();
        while let Expr::Attribute(attr) = receiver {
            receiver = &attr.value;
        }
        name == self.position
            && derived.contains(child.id.as_str())
            && matches!(receiver, Expr::Name(n) if n.id == child.id)
            && call.arguments.is_empty()
    }
}

/// Require all three empty-input defaults next to a single top-level loop.
/// Only the freshly allocated list may serve as the history.
fn history<'a>(setup: [&'a Stmt; 3], outputs: &HashSet<&str>) -> Option<&'a str> {
    let mut list = None;
    let mut remaining = outputs.clone();
    for stmt in setup {
        let (name, value) = assignment(stmt)?;
        if !remaining.remove(name) {
            return None;
        }
        if matches!(value, Expr::List(l) if l.elts.is_empty()) && list.is_none() {
            list = Some(name);
        } else if !value.is_literal_expr()
            && !matches!(value, Expr::Name(n) if !outputs.contains(n.id.as_str()))
        {
            return None;
        }
    }
    list
}

pub(super) fn cohesive(
    body: &[Stmt],
    split: &Split,
    hidden: &[String],
    flow: &Dataflow,
    updates: &Uses,
) -> bool {
    let (before, after) = body.split_at(body.partition_point(|s| s.end() <= split.range.end()));
    let [.., a, b, c, Stmt::For(step)] = before else {
        return false;
    };
    if a.start() != split.range.start()
        || step.end() != split.range.end()
        || !step.orelse.is_empty()
        || !simple_target(&step.target)
        || has_assignment(&step.iter)
        || !updates.deleted.is_empty()
        || !split.updated.is_empty()
        || hidden.len() < 3
    {
        return false;
    }
    let outputs: HashSet<_> = split.outputs.iter().map(String::as_str).collect();
    // Unpacking three values just to hand them off buys very little.
    let mut target = Syntax::default();
    target.visit_expr(&step.target);
    if !target.bound.is_disjoint(&outputs)
        || !after
            .iter()
            .any(|stmt| matches!(stmt, Stmt::If(branch) if reads(&branch.test, &outputs)))
        || updates
            .written
            .iter()
            .chain(updates.changed.iter())
            .any(|id| split.inputs.contains(&flow.names[id]))
    {
        return false;
    }
    let Some(history) = history([a, b, c], &outputs) else {
        return false;
    };
    let Some(paths) = continuing_paths(&step.body) else {
        return false;
    };
    step.body.iter().any(|stmt| {
        let Some((last, Expr::Name(item))) = assignment(stmt) else {
            return false;
        };
        if last == history
            || !split.outputs.iter().any(|s| s == last)
            || !hidden.iter().any(|s| s == item.id.as_str())
        {
            return false;
        }
        let Some(position) = split.outputs.iter().find(|s| *s != history && *s != last) else {
            return false;
        };
        Walk {
            history,
            position,
            last,
            item: item.id.as_str(),
        }
        .connected(&target.bound, &paths)
    })
}
