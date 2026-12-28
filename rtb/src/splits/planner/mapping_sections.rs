//! Adjacent sections that populate a returned mapping through private field aliases.
use super::{
    assignment, inputs, scope::simple_target, Dataflow, Event, Returns, Split, Syntax, Uses,
};
use ruff_python_ast::{Expr, Stmt, StmtIf, UnaryOp};
use ruff_text_size::{Ranged, TextRange};
use std::collections::{HashMap, HashSet};

#[derive(PartialEq, Eq)]
struct Path<'a> {
    base: &'a str,
    keys: Vec<&'a str>,
}

fn path(mut expr: &Expr) -> Option<Path<'_>> {
    let mut keys = vec![];
    while let Expr::Subscript(item) = expr {
        let Expr::StringLiteral(key) = item.slice.as_ref() else {
            return None;
        };
        keys.push(key.value.to_str());
        expr = &item.value;
    }
    keys.reverse();
    Some(Path {
        base: expr.as_name_expr()?.id.as_str(),
        keys,
    })
}

fn deletion(stmt: &Stmt) -> Option<Path<'_>> {
    let [field] = stmt.as_delete_stmt()?.targets.as_slice() else {
        return None;
    };
    path(field)
}

/// Keep an emptiness test with the exact entry it removes, then follow
/// deletion up the same chain of parent mappings.
fn prunes(stmt: &Stmt, alias: Option<&str>, field: &Path) -> bool {
    let Some(guard) = stmt.as_if_stmt() else {
        return false;
    };
    let ([remove], [], Expr::UnaryOp(test)) = (
        guard.body.as_slice(),
        guard.elif_else_clauses.as_slice(),
        guard.test.as_ref(),
    ) else {
        return false;
    };
    test.op == UnaryOp::Not
        && deletion(remove).as_ref() == Some(field)
        && match alias {
            Some(name) => test.operand.as_name_expr().is_some_and(|n| n.id == name),
            None => path(&test.operand).as_ref() == Some(field),
        }
}

fn store(stmt: &Stmt) -> Option<(Path<'_>, &Expr)> {
    let (target, value) = match stmt {
        Stmt::Assign(a) => {
            let [field] = a.targets.as_slice() else {
                return None;
            };
            (field, a.value.as_ref())
        }
        Stmt::Expr(s) => {
            let call = s.value.as_call_expr()?;
            let method = call.func.as_attribute_expr()?;
            let [arg] = call.arguments.args.as_ref() else {
                return None;
            };
            if method.attr.as_str() != "append"
                || !call.arguments.keywords.is_empty()
                || arg.is_starred_expr()
            {
                return None;
            }
            (method.value.as_ref(), arg)
        }
        _ => return None,
    };
    Some((path(target)?, value))
}

struct Updates<'a> {
    root: &'a str,
    alias: &'a str,
    needed: HashSet<&'a str>,
    records: HashSet<&'a str>,
    optional: bool,
    others: HashSet<&'a str>,
}

impl<'a> Updates<'a> {
    /// A deletion belongs with the update that would otherwise populate
    /// the same entry, including a loop appending into a nested collection.
    fn branch(&mut self, branch: &'a StmtIf, guard: Option<&Path>) -> Option<()> {
        let fallback = match branch.elif_else_clauses.as_slice() {
            [] => None,
            [other] if other.test.is_none() => Some(other.body.as_slice()),
            _ => return None,
        };
        if let Some([remove @ Stmt::Delete(_)]) = fallback {
            let field = deletion(remove)?;
            let last = match branch.body.last()? {
                Stmt::For(step) => step.body.last()?,
                last => last,
            };
            let (destination, _) = store(last)?;
            if field.keys.is_empty()
                || field.base != destination.base
                || !destination.keys.starts_with(&field.keys)
                || (field.base != self.alias && field.base != self.root)
            {
                return None;
            }
            if field.base == self.alias {
                self.optional = true;
            } else {
                self.others.insert(field.keys[0]);
            }
            self.visit(&branch.body, Some(&field))?;
        } else if let [Stmt::Raise(_)] = branch.body.as_slice() {
            // A failed parse can raise instead of supplying a
            // record. The successful branch uses the tested value.
            self.visit(fallback?, guard)?;
            if !inputs(&branch.test).any(|name| self.needed.contains(name)) {
                return None;
            }
        } else {
            self.visit(&branch.body, guard)?;
            if let Some(other) = fallback {
                self.visit(other, guard)?;
            }
        }
        self.needed.extend(inputs(&branch.test));
        Some(())
    }

    /// Walk backwards from keyed writes. Each setup must feed a later
    /// value or guard. Only a fresh dictionary can receive private edits.
    fn visit(&mut self, body: &'a [Stmt], guard: Option<&Path>) -> Option<()> {
        for stmt in body.iter().rev() {
            if let Some((name, value)) = assignment(stmt) {
                if !self.needed.remove(name)
                    || (self.records.remove(name) && !value.is_dict_expr())
                    || name == self.alias
                    || name == self.root
                {
                    return None;
                }
                self.needed.extend(inputs(value));
                continue;
            }
            match stmt {
                Stmt::If(branch) => self.branch(branch, guard)?,
                Stmt::For(step)
                    if !step.is_async && step.orelse.is_empty() && simple_target(&step.target) =>
                {
                    self.visit(&step.body, guard)?;
                    self.needed.extend(inputs(&step.iter));
                }
                _ => {
                    let (field, value) = store(stmt)?;
                    if field.keys.is_empty() {
                        return None;
                    }
                    if field.base == self.root {
                        // A second root field can join an alias section only
                        // when the other branch removes that same field.
                        let protected = guard?;
                        if protected.base != self.root || !field.keys.starts_with(&protected.keys) {
                            return None;
                        }
                    } else if field.base != self.alias {
                        if !self.needed.contains(field.base) {
                            return None;
                        }
                        self.records.insert(field.base);
                    }
                    self.needed.extend(inputs(value));
                }
            }
        }
        Some(())
    }
}

#[derive(Default)]
pub(super) struct Sections<'a>(HashMap<TextRange, (&'a str, &'a str)>);

impl<'a> Sections<'a> {
    pub(super) fn find(body: &'a [Stmt], syntax: &Syntax<'a>) -> Self {
        Self::consecutive(body, syntax).unwrap_or_default()
    }

    /// Start at construction and end each section at the final use of
    /// its alias, including any subsequent cleanup of its ancestors.
    fn consecutive(body: &'a [Stmt], syntax: &Syntax<'a>) -> Option<Self> {
        let [before @ .., Stmt::Return(ret)] = body else {
            return None;
        };
        let root = ret.value.as_deref()?.as_name_expr()?.id.as_str();
        let init = before.iter().rposition(|stmt| {
            matches!(assignment(stmt),
            Some((name, Expr::Call(_) | Expr::Dict(_))) if name == root)
        })?;
        let mut rest = &before[init + 1..];
        let mut fields = HashSet::new();
        let mut sections = Self::default();
        while let Some((alias, value @ Expr::Subscript(_))) = rest.first().and_then(assignment) {
            let mut field = path(value)?;
            if alias == root || field.base != root || !fields.insert(*field.keys.first()?) {
                return None;
            }
            let last = syntax.mentions.get(alias)?.iter().map(Ranged::end).max()?;
            let mut count = rest.partition_point(|s| s.start() < last);
            let work = rest.get(1..count)?;
            let (finish, prior) = work.split_last()?;
            let cleanup = prunes(finish, Some(alias), &field);
            let work = if cleanup {
                while field.keys.len() > 1 {
                    field.keys.pop();
                    if !prunes(rest.get(count)?, None, &field) {
                        return None;
                    }
                    count += 1;
                }
                prior
            } else {
                work
            };
            let mut updates = Updates {
                root,
                alias,
                needed: HashSet::new(),
                records: HashSet::new(),
                optional: false,
                others: HashSet::new(),
            };
            updates.visit(work, None)?;
            let range = rest.first()?.range().cover(rest[count - 1].range());
            if !updates.optional
                || !updates.records.is_empty()
                || (!cleanup && !updates.others.is_empty())
                || !fields.is_disjoint(&updates.others)
                || updates.needed.contains(root)
                || updates.needed.contains(alias)
                || !syntax.confined(alias, range)
            {
                return None;
            }
            fields.extend(updates.others);
            sections.0.insert(range, (root, alias));
            rest = &rest[count..];
        }
        (sections.0.len() >= 2).then_some(sections)
    }

    pub(super) fn target(
        &self,
        split: &Split,
        hidden: &[String],
        flow: &Dataflow,
        uses: &[Uses],
    ) -> Option<String> {
        let &(root, alias) = self.0.get(&split.range)?;
        // The root and its alias each have one binding. A second store,
        // even a loop target or a named expression, breaks that link.
        let bindings = flow.steps.iter().filter(|step| {
            matches!(step.event, Event::Write(id) if flow.names[id] == root || flow.names[id] == alias)
        });
        if split.returns != Returns::Never
            || !split.outputs.is_empty()
            || split.inputs.len() > 3
            || !split.inputs.iter().any(|n| n == root)
            || bindings.count() != 2
            || hidden.len() < 2
            || !hidden.iter().any(|n| n == alias)
            || split.updated.iter().any(|n| n != root)
            || uses.iter().any(|u| {
                !u.deleted.is_empty()
                    || u.written.iter().any(|id| {
                        split.inputs.contains(&flow.names[id]) || flow.parameters.contains(id)
                    })
            })
        {
            return None;
        }
        Some(root.to_owned())
    }
}
