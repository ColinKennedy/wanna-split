//! Find objects that clean up when the last variable that holds them goes away.
//!
//! A `TemporaryDirectory` deletes its folder then, even if other code still has
//! the path. A local of the original function lives until that function ends.
//! Inside of a helper it only lives until the helper returns.

use ruff_python_ast::helpers::{any_over_body, any_over_expr};
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Expr, ExprCall, Stmt};
use ruff_text_size::{Ranged, TextRange};

/// Classes and functions of the standard library whose result cleans up in
/// `__del__`, or when it is freed, in a way that other code can notice.
const SELF_CLEANING: [&str; 11] = [
    // The file or folder is deleted, or its contents are gone.
    "TemporaryDirectory",
    "NamedTemporaryFile",
    "TemporaryFile",
    "SpooledTemporaryFile",
    // The memory behind `buf` is released.
    "SharedMemory",
    // Tk forgets the picture or the value, and the widget that shows it goes blank.
    "PhotoImage",
    "BitmapImage",
    "StringVar",
    "IntVar",
    "DoubleVar",
    "BooleanVar",
];
/// The same for the `socket` module. The connection closes, even if its port or
/// file number is still in use. Other libraries have methods with these names.
const SOCKETS: [&str; 4] = ["socket", "socketpair", "create_server", "create_connection"];
/// Methods that do the cleanup right away.
const CLEANERS: [&str; 3] = ["cleanup", "close", "detach"];
/// Methods that are sure to hold on to their argument.
const KEEPERS: [&str; 4] = ["append", "add", "enter_context", "enterContext"];

/// An object that cleans up as soon as no variable holds it.
#[derive(Debug, Clone)]
pub struct SelfCleaning {
    /// The variables that hold the object.
    names: Vec<String>,
    /// The code that makes it.
    made: TextRange,
    /// Statements after which its variables no longer matter. It has cleaned up
    /// by then, or something other than a local variable holds it too.
    settled: Vec<TextRange>,
}

impl SelfCleaning {
    /// Check if a helper with the code in `range` cleans up when it returns,
    /// although the caller still runs. The helper gives back `outputs`.
    pub(crate) fn ends_early(&self, range: TextRange, outputs: &[String]) -> bool {
        range.contains_range(self.made)
            && !self.settled.iter().any(|at| range.contains_range(*at))
            && !self.names.iter().any(|name| outputs.contains(name))
    }
}

/// Find every object of this kind that a function gives to a local variable.
pub(crate) fn find_self_cleaning(body: &[Stmt]) -> Vec<SelfCleaning> {
    let mut finder = Finder::default();
    finder.visit_body(body);

    finder.found
}

#[derive(Default)]
struct Finder<'a> {
    found: Vec<SelfCleaning>,
    /// The statements that run after the current one, in each block around it.
    rest: Vec<&'a [Stmt]>,
}

impl Finder<'_> {
    fn add(&mut self, names: Vec<String>, made: TextRange) {
        let mut object = SelfCleaning {
            names,
            made,
            settled: vec![],
        };
        for body in self.rest.iter().rev() {
            object.follow(body);
        }
        self.found.push(object);
    }

    fn bind(&mut self, targets: &[Expr], value: &Expr, made: TextRange) {
        let is_made = gives(value, &is_self_cleaning);
        // `first = second = value` gives one object two names.
        let (single, several): (Vec<_>, Vec<_>) =
            targets.iter().partition(|target| target.is_name_expr());
        if is_made && !single.is_empty() {
            let names = single.into_iter().flat_map(names).map(str::to_owned);
            self.add(names.collect(), made);
        }
        for target in several {
            match (target, value) {
                (Expr::Tuple(targets), Expr::Tuple(values)) if targets.len() == values.len() => {
                    for (target, value) in targets.iter().zip(values) {
                        self.bind(std::slice::from_ref(target), value, made);
                    }
                }
                // Each end of a `socketpair` closes by itself.
                _ if is_made => {
                    for name in names(target) {
                        self.add(vec![name.to_owned()], made);
                    }
                }
                _ => {}
            }
        }
    }
}

impl<'a> Visitor<'a> for Finder<'a> {
    fn visit_body(&mut self, body: &'a [Stmt]) {
        for (index, stmt) in body.iter().enumerate() {
            self.rest.push(&body[index + 1..]);
            self.visit_stmt(stmt);
            self.rest.pop();
        }
    }

    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            // Another function or class has variables of its own.
            Stmt::FunctionDef(_) | Stmt::ClassDef(_) => return,
            // An attribute or an element keeps the object by itself.
            Stmt::Assign(node) if !node.targets.iter().any(stores_elsewhere) => {
                self.bind(&node.targets, &node.value, stmt.range());
            }
            Stmt::AnnAssign(node) => {
                if let Some(value) = &node.value {
                    self.bind(std::slice::from_ref(&node.target), value, stmt.range());
                }
            }
            Stmt::Try(node) => {
                self.rest.push(&node.finalbody);
                self.visit_body(&node.body);
                for handler in &node.handlers {
                    self.visit_except_handler(handler);
                }
                self.visit_body(&node.orelse);
                self.rest.pop();
                return self.visit_body(&node.finalbody);
            }
            _ => {}
        }
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Lambda(_) => return,
            Expr::Named(node) => {
                self.bind(
                    std::slice::from_ref(&node.target),
                    &node.value,
                    expr.range(),
                );
            }
            _ => {}
        }
        visitor::walk_expr(self, expr);
    }
}

impl SelfCleaning {
    /// Look at what is certain to happen to the object in the rest of a block.
    fn follow(&mut self, body: &[Stmt]) {
        for stmt in body {
            if self.settles(stmt) {
                self.settled.push(stmt.range());
            }
            match stmt {
                Stmt::Assign(node) if gives(&node.value, &|e| self.is_held_by(e)) => {
                    let names = node.targets.iter().flat_map(names);
                    self.names.extend(names.map(str::to_owned));
                }
                // The function can still use the object whenever it is called.
                Stmt::FunctionDef(node) if any_over_body(&node.body, |e| self.is_held_by(e)) => {
                    self.names.push(node.name.to_string());
                }
                Stmt::With(node) => self.follow(&node.body),
                Stmt::Try(node) => {
                    // A handler could carry on after only a part of the body.
                    if node.handlers.is_empty() {
                        self.follow(&node.body);
                    }
                    self.follow(&node.finalbody);
                }
                _ => {}
            }
        }
    }

    fn settles(&self, stmt: &Stmt) -> bool {
        let is_held = |expr: &Expr| self.is_held_by(expr);
        match stmt {
            Stmt::Delete(node) => self.names.len() == 1 && node.targets.iter().any(is_held),
            Stmt::With(node) => node.items.iter().any(|item| {
                // `closing(item)` closes it at the end, like the item itself.
                let manager = match &item.context_expr {
                    Expr::Call(call) if called_name(call) == "closing" => {
                        call.arguments.args.first()
                    }
                    other => Some(other),
                };
                manager.is_some_and(is_held)
            }),
            Stmt::Assign(node) => {
                self.is_settled_by(&node.value)
                    || node.targets.iter().any(stores_elsewhere) && gives(&node.value, &is_held)
            }
            Stmt::Expr(node) => self.is_settled_by(&node.value),
            _ => false,
        }
    }

    fn is_settled_by(&self, value: &Expr) -> bool {
        let cleans_up =
            |expr: &Expr| matches!(expr, Expr::Call(call) if self.is_cleaner(&call.func));

        any_over_expr(value, cleans_up) || self.is_kept_by(value)
    }

    /// Check for a call like `items.append(holder)` or `register(holder.cleanup)`.
    fn is_kept_by(&self, value: &Expr) -> bool {
        let Expr::Call(call) = value else {
            return false;
        };
        let keeps = call.func.is_attribute_expr() && KEEPERS.contains(&called_name(call));
        call.arguments.args.iter().any(|argument| {
            self.is_cleaner(argument) || keeps && gives(argument, &|e| self.is_held_by(e))
        })
    }

    fn is_held_by(&self, expr: &Expr) -> bool {
        matches!(expr, Expr::Name(name) if self.names.iter().any(|held| held == name.id.as_str()))
    }

    /// Check for a method like `holder.cleanup`, whether or not it is called.
    fn is_cleaner(&self, expr: &Expr) -> bool {
        matches!(expr, Expr::Attribute(method)
            if CLEANERS.contains(&method.attr.as_str()) && self.is_held_by(&method.value))
    }
}

/// Check if `value` is the object, or a collection that holds it.
fn gives(value: &Expr, is_object: &dyn Fn(&Expr) -> bool) -> bool {
    let any = |values: &[Expr]| values.iter().any(|value| gives(value, is_object));
    is_object(value)
        || match value {
            Expr::BoolOp(node) => any(&node.values),
            Expr::Dict(node) => node.items.iter().any(|item| gives(&item.value, is_object)),
            Expr::If(node) => gives(&node.body, is_object) || gives(&node.orelse, is_object),
            Expr::List(node) => any(&node.elts),
            Expr::ListComp(node) => gives(&node.elt, is_object),
            Expr::Named(node) => gives(&node.value, is_object),
            Expr::Set(node) => any(&node.elts),
            Expr::Starred(node) => gives(&node.value, is_object),
            Expr::Tuple(node) => any(&node.elts),
            _ => false,
        }
}

fn is_self_cleaning(value: &Expr) -> bool {
    let Expr::Call(call) = value else {
        return false;
    };
    // `NamedTemporaryFile(delete=False)` leaves its file alone.
    let is_permanent = call.arguments.find_keyword("delete").is_some_and(
        |keyword| matches!(&keyword.value, Expr::BooleanLiteral(literal) if !literal.value),
    );

    let name = called_name(call);
    let is_socket = SOCKETS.contains(&name)
        && match call.func.as_ref() {
            Expr::Attribute(attribute) => {
                matches!(attribute.value.as_ref(), Expr::Name(module) if module.id == "socket")
            }
            _ => true,
        };

    !is_permanent && (is_socket || SELF_CLEANING.contains(&name))
}

fn called_name(call: &ExprCall) -> &str {
    match call.func.as_ref() {
        Expr::Name(name) => name.id.as_str(),
        Expr::Attribute(attribute) => attribute.attr.as_str(),
        _ => "",
    }
}

/// Check if an assignment to `target` writes to an attribute or an element.
fn stores_elsewhere(target: &Expr) -> bool {
    match target {
        Expr::Attribute(_) | Expr::Subscript(_) => true,
        Expr::List(node) => node.elts.iter().any(stores_elsewhere),
        Expr::Starred(node) => stores_elsewhere(&node.value),
        Expr::Tuple(node) => node.elts.iter().any(stores_elsewhere),
        _ => false,
    }
}

/// Get the variables that an assignment to `target` writes.
fn names(target: &Expr) -> Vec<&str> {
    match target {
        Expr::List(node) => node.elts.iter().flat_map(names).collect(),
        Expr::Name(node) => vec![node.id.as_str()],
        Expr::Starred(node) => names(&node.value),
        Expr::Tuple(node) => node.elts.iter().flat_map(names).collect(),
        _ => vec![],
    }
}
