//! Scope-sensitive regions that need not disqualify the rest of a function.
use super::{Dataflow, Event, Split, Syntax};
use crate::functions::imported_name;
use ruff_python_ast::{
    visitor::{self, Visitor},
    Alias, Comprehension, ExceptHandler, Expr, ExprCall, ExprGenerator, Pattern, Stmt,
    StmtFunctionDef,
};
use ruff_text_size::{Ranged, TextRange};
use std::collections::{HashMap, HashSet};

#[derive(Default, Clone, Copy)]
enum Owner {
    #[default]
    Module,
    Class,
    Function(TextRange),
}

/// A function's dataflow omits both module globals and closure reads. Only
/// the former remain available to a helper outside the enclosing function.
#[derive(Default)]
pub(super) struct Scopes<'a> {
    owner: Owner,
    bindings: HashMap<&'a str, HashSet<TextRange>>,
    shadowed: HashSet<&'a str>,
}

impl<'a> Scopes<'a> {
    pub(super) fn new(body: &'a [Stmt]) -> Self {
        let mut scopes = Self::default();
        scopes.visit_body(body);
        scopes
    }

    fn bind(&mut self, name: &'a str) {
        match self.owner {
            Owner::Function(range) => {
                self.bindings.entry(name).or_default().insert(range);
            }
            Owner::Module if name == "*" => {
                self.shadowed.extend(["min", "max", "len", "enumerate"])
            }
            Owner::Module if matches!(name, "min" | "max" | "len" | "enumerate") => {
                self.shadowed.insert(name);
            }
            // Class attributes are not visible as bare names to methods.
            _ => {}
        }
    }

    pub(super) fn shadows_measurement(&self) -> bool {
        self.shadowed.contains("len") || self.shadowed.contains("enumerate")
    }

    pub(super) fn barriers(
        &self,
        function: &'a StmtFunctionDef,
        flow: &'a Dataflow,
        syntax: &Syntax<'a>,
    ) -> ScopeBarriers<'a> {
        let mut barriers = ScopeBarriers {
            shadowed: self.shadowed.clone(),
            ..ScopeBarriers::default()
        };
        let mut locals = flow.parameters.clone();
        for step in &flow.steps {
            if let Event::Write(id) = step.event {
                locals.insert(id);
            }
        }
        let local: HashSet<_> = locals.iter().map(|id| flow.names[id].as_str()).collect();
        for (&name, mentions) in &syntax.mentions {
            // A bare annotation also creates a local binding even though
            // it produces no dataflow write. Don't move its unbound read.
            let bound = self
                .bindings
                .get(name)
                .is_some_and(|ranges| ranges.iter().any(|r| r.contains_range(function.range())));
            if !local.contains(name) && (bound || name == "__class__") {
                barriers.captures.extend(mentions);
            }
            if matches!(name, "min" | "max") && bound {
                barriers.shadowed.insert(name);
            }
        }
        barriers.visit_body(&function.body);
        barriers
    }
}

impl<'a> Visitor<'a> for Scopes<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        let outer = self.owner;
        match stmt {
            Stmt::FunctionDef(f) => {
                self.bind(f.name.as_str());
                // Defaults and decorators run in the surrounding scope.
                for decorator in &f.decorator_list {
                    self.visit_decorator(decorator);
                }
                self.visit_parameters(&f.parameters);
                self.owner = Owner::Function(f.range());
                for parameter in f.parameters.iter() {
                    self.bind(parameter.name().as_str());
                }
                self.visit_body(&f.body);
            }
            Stmt::ClassDef(c) => {
                self.bind(c.name.as_str());
                self.owner = Owner::Class;
                self.visit_body(&c.body);
            }
            _ => visitor::walk_stmt(self, stmt),
        }
        self.owner = outer;
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        if let Expr::Name(name) = expr {
            if !name.ctx.is_load() {
                self.bind(name.id.as_str());
            }
        }
        visitor::walk_expr(self, expr);
    }

    fn visit_alias(&mut self, alias: &'a Alias) {
        self.bind(imported_name(alias));
    }

    fn visit_comprehension(&mut self, clause: &'a Comprehension) {
        // Loop targets stay in the comprehension, unlike assignment expressions.
        self.visit_expr(&clause.iter);
        for condition in &clause.ifs {
            self.visit_expr(condition);
        }
    }

    fn visit_except_handler(&mut self, handler: &'a ExceptHandler) {
        let ExceptHandler::ExceptHandler(details) = handler;
        if let Some(name) = &details.name {
            self.bind(name.as_str());
        }
        visitor::walk_except_handler(self, handler);
    }

    fn visit_pattern(&mut self, pattern: &'a Pattern) {
        let name = match pattern {
            Pattern::MatchAs(node) => node.name.as_ref(),
            Pattern::MatchStar(node) => node.name.as_ref(),
            Pattern::MatchMapping(node) => node.rest.as_ref(),
            _ => None,
        };
        if let Some(name) = name {
            self.bind(name.as_str());
        }
        visitor::walk_pattern(self, pattern);
    }
}

#[derive(Default)]
pub(super) struct ScopeBarriers<'a> {
    definitions: Vec<TextRange>,
    captures: Vec<TextRange>,
    protected: HashSet<&'a str>,
    shadowed: HashSet<&'a str>,
    blocked: bool,
}

impl<'a> ScopeBarriers<'a> {
    pub(super) fn excludes(&self, split: &Split) -> bool {
        self.blocked
            || self
                .captures
                .iter()
                .any(|at| split.range.contains_range(*at))
            || self.definitions.iter().any(|definition| {
                definition.start() < split.range.end() && split.range.start() < definition.end()
            })
            || split
                .moved
                .iter()
                .chain(&split.inputs)
                .chain(&split.outputs)
                .any(|name| self.protected.contains(name.as_str()))
    }

    fn consumes_generator(&self, call: &ExprCall) -> bool {
        let [Expr::Generator(generator)] = call.arguments.args.as_ref() else {
            return false;
        };
        let direct = match call.func.as_ref() {
            Expr::Name(name) => {
                matches!(name.id.as_str(), "min" | "max")
                    && !self.shadowed.contains(name.id.as_str())
            }
            Expr::Attribute(attr) => {
                attr.attr.as_str() == "join"
                    && matches!(attr.value.as_ref(), Expr::StringLiteral(_))
            }
            _ => false,
        };
        direct && call.arguments.keywords.is_empty() && self_contained(generator)
    }
}

impl<'a> Visitor<'a> for ScopeBarriers<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if let Stmt::FunctionDef(definition) = stmt {
            self.definitions.push(stmt.range());
            // Include decorators, defaults and annotations. Conservatively
            // reserve even a homonym local to the nested function.
            let mut syntax = Syntax::default();
            visitor::walk_stmt(&mut syntax, stmt);
            self.blocked |= syntax.sensitive;
            self.protected.insert(definition.name.as_str());
            self.protected.extend(syntax.mentions.into_keys());
        }
        // Also inspect deeper definitions, which Syntax deliberately skips.
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Call(call) if self.consumes_generator(call) => {}
            Expr::Generator(_) => self.blocked = true,
            _ => visitor::walk_expr(self, expr),
        }
    }
}

fn simple_target(target: &Expr) -> bool {
    match target {
        Expr::Name(_) => true,
        Expr::Tuple(tuple) => tuple.elts.iter().all(simple_target),
        _ => false,
    }
}

// Python evaluates the outer iterable immediately. Only the filters
// and element run later, and neither may depend on an enclosing binding.
fn self_contained(generator: &ExprGenerator) -> bool {
    let [clause] = generator.generators.as_slice() else {
        return false;
    };
    if clause.is_async || !matches!(&clause.iter, Expr::Name(_)) || !simple_target(&clause.target) {
        return false;
    }
    let mut target = Syntax::default();
    target.visit_expr(&clause.target);
    let mut delayed = Syntax::default();
    delayed.visit_expr(&generator.elt);
    for condition in &clause.ifs {
        delayed.visit_expr(condition);
    }
    !delayed.sensitive
        && delayed.bound.is_empty()
        && delayed
            .mentions
            .keys()
            .all(|name| target.bound.contains(name))
}
