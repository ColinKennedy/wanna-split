//! Decide whether two statements can trade places, and how certain that is.
//!
//! A moved statement passes its neighbors one at a time, so it is enough to
//! look at pairs. [`Proof::commutes`] turns down a pair if the order matters
//! for sure. [`Proof::judge`] then says whether anything else could notice.
//!
//! "Proven safe" means that the statement only binds plain local names, to
//! constants or to other locals that certainly have a value. Python runs no
//! other code for that and it cannot fail. Nothing that it passes uses the new
//! names or changes the others, and nothing reads the new names on a way out of
//! the statements that it passes. The new names have no earlier value whose
//! cleanup could come sooner or later, and no nested function shares any of the
//! names. So every other operation happens in the same order and sees the same
//! values.
//!
//! This leaves out what Python does not define: when it collects cycles, in
//! which order it clears the variables of a function that returns, and what a
//! debugger or a look at the frame can see.
use super::super::{Dataflow, Event, NameSet, Statement, Subject};
use ruff_python_ast::statement_visitor::{self, StatementVisitor};
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Expr, Stmt, UnaryOp};
use ruff_text_size::{Ranged, TextRange};
use serde::Serialize;

/// Whether the move itself can change what the function does.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize)]
pub enum Safety {
    #[serde(rename = "proven safe")]
    Proven,
    #[serde(rename = "needs review")]
    Review,
}

/// What one statement does to the variables and the paths of its function.
#[derive(Default)]
struct Footprint {
    /// Everything that it reads, writes, changes or hands to a nested function.
    touched: NameSet,
    /// What it binds, unbinds or changes in place.
    altered: NameSet,
    /// Just the names that it binds.
    written: NameSet,
    /// Whether it can end the block early, by design and not by accident.
    leaves: bool,
    /// Whether it says something about the function as a whole.
    is_fixed: bool,
}

impl Footprint {
    fn new(flow: &Dataflow, statement: &Statement) -> Self {
        let mut footprint = Self::default();
        for step in statement
            .steps
            .iter()
            .flat_map(|steps| &flow.steps[steps.clone()])
        {
            match &step.event {
                Event::Read(name) => footprint.touched.insert(*name),
                Event::Write(name) => {
                    footprint.altered.insert(*name);
                    footprint.written.insert(*name);
                }
                Event::Change(name) | Event::Delete(name) | Event::Expire(name) => {
                    footprint.altered.insert(*name);
                }
                Event::Capture(names) => footprint.touched.extend(names),
                Event::Return(_) | Event::Raise | Event::Await => footprint.leaves = true,
                Event::Nothing | Event::NotNone(_) => {}
            }
        }
        footprint.touched.extend(&footprint.altered.clone());
        for anchor in flow
            .anchors
            .iter()
            .filter(|anchor| statement.range.contains(anchor.offset))
        {
            match anchor.target {
                // A `yield`, `global` or `nonlocal`.
                None => footprint.is_fixed = true,
                Some(target) => footprint.leaves |= !statement.range.contains_range(target),
            }
        }
        footprint
    }
}

/// One statement, as code and as steps of its function.
#[derive(Clone, Copy)]
pub(super) struct Piece<'a> {
    pub stmt: &'a Stmt,
    pub statement: &'a Statement,
}

impl Piece<'_> {
    /// Check for a call whose result nobody keeps, so it is there for its effect.
    fn has_effect(&self) -> bool {
        let mut effects = Effects::default();
        effects.visit_stmt(self.stmt);
        effects.is_found
    }
}

#[derive(Default)]
struct Effects {
    is_found: bool,
}

impl<'a> StatementVisitor<'a> for Effects {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::Expr(node) => self.is_found |= !constant(&node.value, &|_| false),
            Stmt::FunctionDef(_) => {}
            _ => statement_visitor::walk_stmt(self, stmt),
        }
    }
}

pub(super) struct Proof<'a> {
    subject: &'a Subject<'a>,
    source: &'a str,
    locals: NameSet,
    /// The variables that code outside of the normal order can see.
    shared: NameSet,
}

impl<'a> Proof<'a> {
    pub(super) fn new(subject: &'a Subject<'a>, source: &'a str) -> Self {
        let flow = subject.flow;
        let mut locals = flow.parameters.clone();
        let mut shared = flow.shared.clone();
        shared.extend(&flow.entangled);
        for step in &flow.steps {
            match &step.event {
                Event::Write(name) => locals.insert(*name),
                Event::Capture(names) => shared.extend(names),
                _ => {}
            }
        }
        Self {
            subject,
            source,
            locals: locals.without(&flow.shared),
            shared,
        }
    }

    /// Check that a statement does one plain thing that could happen elsewhere.
    pub(super) fn may_leave(&self, Piece { stmt, statement }: Piece) -> bool {
        let is_simple = match stmt {
            Stmt::Assign(_) | Stmt::AugAssign(_) | Stmt::Import(_) | Stmt::ImportFrom(_) => true,
            Stmt::AnnAssign(node) => node.value.is_some(),
            // A lone constant does nothing, so nobody needs advice about it.
            Stmt::Expr(node) => !constant(&node.value, &|_| false),
            _ => false,
        };
        let flow = self.subject.flow;
        let footprint = Footprint::new(flow, statement);
        let is_reached = statement
            .steps
            .iter()
            .any(|steps| self.subject.known[steps.start].is_some());
        is_simple
            && is_reached
            && !footprint.leaves
            && !footprint.is_fixed
            && footprint.altered.and(&flow.shared).is_empty()
    }

    /// Check if a statement only gives plain names a value that is at hand.
    pub(super) fn is_plain(&self, Piece { stmt, statement }: Piece) -> bool {
        let is_known = |name: &str| {
            let flow = self.subject.flow;
            let id = flow.names.iter().position(|other| other == name);
            id.is_some_and(|id| {
                !self.shared.contains(id)
                    && statement
                        .steps
                        .iter()
                        .filter_map(|steps| self.subject.known[steps.start].as_ref())
                        .all(|known| known.written.contains(id))
            })
        };
        match stmt {
            Stmt::Assign(node) => {
                node.targets.iter().all(Expr::is_name_expr) && constant(&node.value, &is_known)
            }
            Stmt::AnnAssign(node) => {
                node.target.is_name_expr()
                    && node
                        .value
                        .as_deref()
                        .is_some_and(|value| constant(value, &is_known))
            }
            _ => false,
        }
    }

    /// Check that no variable and no way out fixes the order of two neighbors.
    pub(super) fn commutes(&self, moved: Piece, other: Piece) -> bool {
        let flow = self.subject.flow;
        let mine = Footprint::new(flow, moved.statement);
        let theirs = Footprint::new(flow, other.statement);
        let is_plain = self.is_plain(moved);
        let is_read_outside = other.statement.steps.iter().any(|steps| {
            flow.steps[steps.clone()]
                .iter()
                .flat_map(|step| &step.next)
                .any(|(next, _)| {
                    !steps.contains(next)
                        && *next != steps.end
                        && !self.subject.needed[*next].and(&mine.written).is_empty()
                })
        });
        mine.altered.and(&theirs.touched).is_empty()
            && theirs.altered.and(&mine.touched).is_empty()
            && !theirs.is_fixed
            && !is_read_outside
            // Any other statement could do something that the exit prevents.
            && (is_plain || !theirs.leaves)
            // Nobody can tell which objects a call changes for its effect.
            && (is_plain
                || self.is_plain(other)
                || !moved.has_effect() && !other.has_effect())
    }

    /// Get the variables that a statement binds or changes in place.
    pub(super) fn list_altered(&self, statement: &Statement) -> Vec<String> {
        let footprint = Footprint::new(self.subject.flow, statement);
        self.subject.to_strings(&footprint.altered)
    }

    /// Say whether anything at all could notice that a statement moved.
    pub(super) fn judge(&self, piece: Piece) -> (Safety, String) {
        if let Some(doubt) = self.find_doubt(piece) {
            return (Safety::Review, doubt);
        }
        let Footprint {
            touched, written, ..
        } = Footprint::new(self.subject.flow, piece.statement);
        let copied = touched.without(&written);
        let targets = self.list(&written);
        let reason = if copied.is_empty() {
            format!("it only stores a constant in {targets}, which nothing it passes uses")
        } else {
            let copied = self.list(&copied);
            format!("it only stores {copied} in {targets}, and nothing it passes changes those")
        };
        (Safety::Proven, reason)
    }

    fn list(&self, names: &NameSet) -> String {
        let names: Vec<_> = self
            .subject
            .to_strings(names)
            .iter()
            .map(|name| format!("`{name}`"))
            .collect();
        names.join(" and ")
    }

    fn find_doubt(&self, piece: Piece) -> Option<String> {
        if !self.is_plain(piece) {
            return Some(self.describe_work(piece.stmt));
        }
        let written = Footprint::new(self.subject.flow, piece.statement).written;
        let shared = written.and(&self.shared);
        if !shared.is_empty() {
            return Some(format!(
                "a nested function can read {} at any time",
                self.list(&shared)
            ));
        }
        let mut replaced = NameSet::default();
        for steps in &piece.statement.steps {
            if let Some(known) = &self.subject.known[steps.start] {
                replaced.extend(&known.maybe_written.and(&written));
            }
        }
        (!replaced.is_empty()).then(|| {
            format!(
                "{} may already hold an object, and replacing it can run its cleanup code",
                self.list(&replaced)
            )
        })
    }

    /// Name the part of a statement that is the most likely to matter.
    fn describe_work(&self, stmt: &Stmt) -> String {
        let (targets, value) = match stmt {
            Stmt::Import(_) | Stmt::ImportFrom(_) => {
                return "an import can run code or fail".to_owned()
            }
            Stmt::AugAssign(node) => {
                return format!(
                    "updating {} can run code or fail",
                    self.quote(node.target.range())
                )
            }
            Stmt::Assign(node) => (node.targets.as_slice(), Some(node.value.as_ref())),
            Stmt::AnnAssign(node) => (std::slice::from_ref(&*node.target), node.value.as_deref()),
            Stmt::Expr(node) => (&[][..], Some(node.value.as_ref())),
            _ => (&[][..], None),
        };
        let mut work = Work::default();
        if let Some(value) = value {
            work.visit_expr(value);
        }
        if let Some((Kind::Call, range)) = work.worst {
            return Kind::Call.explain(&self.quote(range));
        }
        if let Some(target) = targets.iter().find(|target| !target.is_name_expr()) {
            return format!(
                "storing {} can run code or fail",
                self.quote(target.range())
            );
        }
        let (kind, range) = work.worst.unwrap_or((Kind::Other, stmt.range()));
        if kind == Kind::Name {
            let name = &self.source[range];
            let flow = self.subject.flow;
            let id = flow.names.iter().position(|other| other == name);
            return match id.filter(|id| self.locals.contains(*id)) {
                Some(id) if self.shared.contains(id) => {
                    format!("a nested function can share `{name}`")
                }
                Some(_) => format!("`{name}` may not have a value there"),
                None => format!("other code can change `{name}`, which is not a local variable"),
            };
        }
        kind.explain(&self.quote(range))
    }

    /// Show a piece of source code on a single line.
    fn quote(&self, range: TextRange) -> String {
        const LONGEST: usize = 48;
        let mut text = self.source[range]
            .split_whitespace()
            .collect::<Vec<_>>()
            .join(" ");
        if text.chars().count() > LONGEST {
            text = text.chars().take(LONGEST - 3).collect::<String>() + "...";
        }
        format!("`{text}`")
    }
}

/// Check that Python can build a value without running any other code.
///
/// Apart from literals it can only use names that `is_known` accepts.
fn constant(expr: &Expr, is_known: &dyn Fn(&str) -> bool) -> bool {
    match expr {
        Expr::Name(name) => is_known(&name.id),
        Expr::List(node) => node.elts.iter().all(|item| constant(item, is_known)),
        Expr::Tuple(node) => node.elts.iter().all(|item| constant(item, is_known)),
        Expr::Set(node) => node.elts.iter().all(hashable),
        Expr::Dict(node) => node
            .items
            .iter()
            .all(|item| item.key.as_ref().is_some_and(hashable) && constant(&item.value, is_known)),
        Expr::BytesLiteral(_) => true,
        _ => hashable(expr),
    }
}

/// Check for a constant that can be a key. A list cannot, and Python can be told
/// to fail when it compares bytes to text.
fn hashable(expr: &Expr) -> bool {
    match expr {
        Expr::Tuple(node) => node.elts.iter().all(hashable),
        Expr::UnaryOp(node) => {
            matches!(node.op, UnaryOp::USub | UnaryOp::UAdd)
                && node.operand.is_number_literal_expr()
        }
        Expr::StringLiteral(_)
        | Expr::NumberLiteral(_)
        | Expr::BooleanLiteral(_)
        | Expr::NoneLiteral(_)
        | Expr::EllipsisLiteral(_) => true,
        _ => false,
    }
}

/// What an expression does, from the least to the most suspicious.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Kind {
    Name,
    Other,
    Attribute,
    Subscript,
    Call,
}

impl Kind {
    fn explain(self, code: &str) -> String {
        match self {
            Self::Name | Self::Other => format!("evaluating {code} can run code or fail"),
            Self::Attribute => format!("reading {code} can run code or fail"),
            Self::Subscript => format!("looking up {code} can run code or fail"),
            Self::Call => format!("calling {code} can have effects or fail"),
        }
    }
}

/// Find the most suspicious part of an expression. The outermost one wins a tie.
#[derive(Default)]
struct Work {
    worst: Option<(Kind, TextRange)>,
}

impl<'a> Visitor<'a> for Work {
    fn visit_expr(&mut self, expr: &'a Expr) {
        let kind = match expr {
            Expr::Name(_) => Some(Kind::Name),
            Expr::Attribute(_) => Some(Kind::Attribute),
            Expr::Subscript(_) => Some(Kind::Subscript),
            Expr::Call(_) => Some(Kind::Call),
            Expr::List(_) | Expr::Tuple(_) => None,
            _ if constant(expr, &|_| false) => None,
            _ => Some(Kind::Other),
        };
        if let Some(kind) = kind {
            if self.worst.is_none_or(|(worst, _)| kind > worst) {
                self.worst = Some((kind, expr.range()));
            }
        }
        visitor::walk_expr(self, expr);
    }
}
