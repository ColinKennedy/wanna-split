//! Scope-sensitive regions that need not disqualify the rest of a function.
mod lambdas;

use super::{Dataflow, Event, Split, Syntax};
use crate::functions::imported_name;
use ruff_python_ast::{
    visitor::{self, Visitor},
    Alias, Comprehension, ExceptHandler, Expr, ExprCall, ExprGenerator, Pattern, Stmt,
    StmtFunctionDef, TypeParams,
};
use ruff_text_size::{Ranged, TextRange};
use std::collections::{HashMap, HashSet};

const BUILTINS: [&str; 16] = [
    "any",
    "all",
    "min",
    "max",
    "sum",
    "len",
    "enumerate",
    "next",
    "zip",
    "set",
    "list",
    "tuple",
    "sorted",
    "isinstance",
    "open",
    "print",
];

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
    depth: usize,
    nested: HashSet<TextRange>,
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
            Owner::Module if name == "*" => self.shadowed.extend(BUILTINS),
            Owner::Module if BUILTINS.contains(&name) => {
                self.shadowed.insert(name);
            }
            // Class attributes are not visible as bare names to methods.
            _ => {}
        }
    }

    // Unlike ordinary class attributes, type parameters are visible as
    // bare names in methods as well as in the generic function itself.
    fn bind_type_parameters(&mut self, parameters: Option<&'a TypeParams>, range: TextRange) {
        if let Some(parameters) = parameters {
            for parameter in parameters {
                self.bindings
                    .entry(parameter.name().as_str())
                    .or_default()
                    .insert(range);
            }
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
            enclosed: self.nested.contains(&function.range()),
            ..ScopeBarriers::default()
        };
        let mut locals = flow.parameters.clone();
        for step in &flow.steps {
            if let Event::Write(id) = step.event {
                locals.insert(id);
            }
        }
        let local: HashSet<_> = locals.iter().map(|id| flow.names[id].as_str()).collect();
        let shared: HashSet<_> = flow
            .shared
            .iter()
            .map(|id| flow.names[id].as_str())
            .collect();
        let bound = |name: &str| {
            self.bindings
                .get(name)
                .is_some_and(|ranges| ranges.iter().any(|r| r.contains_range(function.range())))
        };
        for (&name, mentions) in &syntax.mentions {
            // A bare annotation also creates a local binding even though
            // it produces no dataflow write. Don't move its unbound read.
            let captured = bound(name);
            if shared.contains(name) || (!local.contains(name) && (captured || name == "__class__"))
            {
                barriers.captures.extend(mentions);
            }
            if BUILTINS.contains(&name) && (captured || syntax.bound.contains(name)) {
                barriers.shadowed.insert(name);
            }
        }
        barriers.locals = local;
        barriers.visit_body(&function.body);
        if barriers.protected.contains("__class__")
            || !shared.is_disjoint(&barriers.protected)
            || barriers
                .protected
                .iter()
                .any(|name| !barriers.locals.contains(name) && bound(name))
        {
            barriers.enclosed = true;
        }
        barriers
    }
}

impl<'a> Visitor<'a> for Scopes<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        let outer = self.owner;
        match stmt {
            Stmt::FunctionDef(f) => {
                self.bind(f.name.as_str());
                self.bind_type_parameters(f.type_params.as_deref(), f.range());
                if self.depth > 0 {
                    self.nested.insert(f.range());
                }
                // Defaults and decorators run in the surrounding scope.
                for decorator in &f.decorator_list {
                    self.visit_decorator(decorator);
                }
                self.visit_parameters(&f.parameters);
                self.owner = Owner::Function(f.range());
                for parameter in f.parameters.iter() {
                    self.bind(parameter.name().as_str());
                }
                self.depth += 1;
                self.visit_body(&f.body);
                self.depth -= 1;
            }
            Stmt::ClassDef(c) => {
                self.bind(c.name.as_str());
                self.bind_type_parameters(c.type_params.as_deref(), c.range());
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

#[derive(Clone, Copy, PartialEq, Eq)]
pub(super) enum Ownership {
    Ordinary,
    Record,
    Closure,
    Adapter,
    Mutation,
    Stream,
    Resources,
    Partition,
    SelectedCallable,
    /// Every local function moves, with what builds or calls it.
    LocalFunctions,
    /// One object that every branch changes. Local functions stay behind.
    SharedTarget,
    /// A whole branch, including every comprehension in it.
    Branch,
    /// The one eagerly consumed generator call or local sort key.
    Printed(TextRange),
}

#[derive(Default)]
pub(super) struct ScopeBarriers<'a> {
    locals: HashSet<&'a str>,
    definitions: Vec<TextRange>,
    enclosed: bool,
    contexts: Vec<TextRange>,
    custom_generator: Option<TextRange>,
    collected: Vec<TextRange>,
    lambdas: lambdas::Lambdas<'a>,
    type_test: Option<(TextRange, &'a str)>,
    captures: Vec<TextRange>,
    protected: HashSet<&'a str>,
    shadowed: HashSet<&'a str>,
    /// Whether a comprehension stores its items in an outside object.
    stores_items: bool,
    blocked: bool,
}

impl<'a> ScopeBarriers<'a> {
    /// Introducing a binding can shadow an existing use even in a nested
    /// function, a global read or an argument the caller never reads.
    pub(super) fn find_unused(&self, base: &str, syntax: &Syntax, flow: &Dataflow) -> String {
        let mut name = base.to_owned();
        let mut suffix = 1;
        while self.protected.contains(name.as_str())
            || self.lambdas.captures(name.as_str())
            || syntax.mentions.contains_key(name.as_str())
            || flow.names.contains(&name)
        {
            suffix += 1;
            name = format!("{base}_{suffix}");
        }
        name
    }

    /// Say if a helper would hide something that the caller has to show, such as
    /// a type test that picks a local function or what a `lambda` reads later.
    pub(super) fn pins(&self, range: TextRange, outputs: &[String]) -> bool {
        self.tests_type_in(range)
            || self.captures.iter().any(|at| range.contains_range(*at))
            || outputs.iter().any(|name| self.lambdas.captures(name))
    }

    /// A type test often picks a local function. Keep the two together.
    fn tests_type_in(&self, range: TextRange) -> bool {
        self.type_test
            .is_some_and(|(at, _)| range.contains_range(at))
    }

    pub(super) fn excludes(&self, split: &Split) -> bool {
        self.excludes_except(split, Ownership::Ordinary)
    }

    pub(super) fn collects_in(&self, range: TextRange) -> bool {
        self.collected.iter().any(|at| range.contains_range(*at))
    }

    pub(super) fn excludes_except(&self, split: &Split, ownership: Ownership) -> bool {
        if self.blocked
            || self.stores_items && ownership != Ownership::Branch
            || self.lambdas.excludes(split, ownership)
            || (self
                .collected
                .iter()
                .any(|at| split.range.contains_range(*at) && ownership != Ownership::Printed(*at))
                && ownership != Ownership::Record
                && (split.inputs.len() != 1 || split.outputs.len() != 2))
            || self.tests_type_in(split.range) && ownership != Ownership::LocalFunctions
            || self
                .custom_generator
                .is_some_and(|at| ownership != Ownership::Record || !split.range.contains_range(at))
            || self
                .captures
                .iter()
                .any(|at| split.range.contains_range(*at))
        {
            return true;
        }
        // Suppressed failures are part of the planner's control flow.
        // Only the specialized in-place operations may enter a suite.
        if !self.permits_contexts(split, ownership) {
            return true;
        }
        if ownership == Ownership::Adapter {
            // The callback analysis verifies each binding captured by the
            // returned function. Other local definitions may call the result.
            return self.enclosed;
        }
        if ownership == Ownership::Closure {
            // All protected names belong to this one definition. A second
            // definition or an enclosing function may share those bindings.
            return self.enclosed
                || !matches!(self.definitions.as_slice(), [only] if split.range.contains_range(*only));
        }
        if ownership == Ownership::LocalFunctions {
            return self.enclosed
                || self
                    .definitions
                    .iter()
                    .any(|at| !split.range.contains_range(*at));
        }
        if ownership == Ownership::SharedTarget {
            // The range gives no variable a new value that a local function
            // could miss. It only changes objects that both sides share.
            // Without local functions, the evidence can judge the range.
            return self.enclosed
                || self.definitions.is_empty()
                || self
                    .definitions
                    .iter()
                    .any(|at| at.end() > split.range.start())
                || split
                    .moved
                    .iter()
                    .any(|name| self.protected.contains(name.as_str()));
        }
        if ownership == Ownership::SelectedCallable {
            // Both definitions and the type test remain in the caller.
            // The two inputs may be captured, but no private binding may be.
            return self.enclosed
                || self.definitions.len() != 2
                || self
                    .definitions
                    .iter()
                    .any(|r| r.end() > split.range.start())
                || split
                    .moved
                    .iter()
                    .any(|n| self.protected.contains(n.as_str()));
        }
        self.definitions.iter().any(|definition| {
            definition.start() < split.range.end() && split.range.start() < definition.end()
        }) || split
            .moved
            .iter()
            .chain(&split.inputs)
            .chain(&split.outputs)
            .any(|name| self.protected.contains(name.as_str()))
    }

    fn permits_contexts(&self, split: &Split, ownership: Ownership) -> bool {
        if self.contexts.is_empty() || ownership == Ownership::Stream {
            return true;
        }
        // Each handle stays with its entire context. An enclosing
        // manager could still observe a partially completed operation.
        if ownership == Ownership::Resources {
            return self.contexts.iter().all(|range| {
                range.intersect(split.range).is_none() || split.range.contains_range(*range)
            });
        }
        if ownership == Ownership::Mutation
            && matches!(self.contexts.as_slice(), [only] if only.contains_range(split.range))
            && split.outputs.is_empty()
        {
            return true;
        }
        self.contexts
            .iter()
            .all(|range| range.intersect(split.range).is_none())
    }

    pub(super) fn selected_source(&self, test: &Expr) -> Option<&'a str> {
        let (range, source) = self.type_test?;
        (range == test.range()).then_some(source)
    }

    fn tests_item_type(&self, generator: &ExprGenerator, clause: &Comprehension) -> bool {
        let Expr::Call(test) = generator.elt.as_ref() else {
            return false;
        };
        let [Expr::Name(item), Expr::Name(kind)] = test.arguments.args.as_ref() else {
            return false;
        };
        let allowed = HashSet::from(["isinstance", kind.id.as_str()]);
        clause.ifs.is_empty()
            && self.builtin(&test.func, "isinstance")
            && test.arguments.keywords.is_empty()
            && matches!(&clause.target, Expr::Name(n) if n.id == item.id)
            && !allowed.contains(item.id.as_str())
            && !self.locals.contains(kind.id.as_str())
            && simple_reads(generator, clause, Some(&allowed))
    }

    fn consumes_generator(&mut self, call: &'a ExprCall) -> bool {
        let [Expr::Generator(generator), rest @ ..] = call.arguments.args.as_ref() else {
            return false;
        };
        if !call.arguments.keywords.is_empty() {
            return false;
        }
        let [clause] = generator.generators.as_slice() else {
            return false;
        };
        if clause.is_async || !simple_target(&clause.target) {
            return false;
        }
        // The builtin constructs its collection before the next statement.
        // The iterable is evaluated in the caller's scope, even when it
        // contains a fallback such as `record.items or []`. Check any
        // nested scopes there separately from the per-item expression.
        if rest.is_empty()
            && (self.builtin(&call.func, "set") || self.builtin(&call.func, "list"))
            && simple_reads(generator, clause, None)
        {
            // Iteration can mutate a caller-owned row. Keep the call in
            // place without vetoing unrelated work on either side of it.
            if super::mutation::has_write(&call.arguments.args[0]) {
                self.captures.push(call.range());
            }
            self.visit_expr(&clause.iter);
            return true;
        }
        // A one-argument sum consumes the mapped values immediately. The
        // mapping function can be a module binding. It must not be another
        // local whose lifetime or binding the outlined loop would change.
        if self.builtin(&call.func, "sum") && rest.is_empty() {
            if generator.elt.is_bin_op_expr()
                && clause.ifs.is_empty()
                && simple_reads(generator, clause, None)
                && !ruff_python_ast::helpers::any_over_expr(&generator.elt, Expr::is_call_expr)
            {
                return self.local_iterable(&clause.iter) || self.paired_slices(&clause.iter);
            }
            let Expr::Call(map) = generator.elt.as_ref() else {
                return false;
            };
            let [argument] = map.arguments.args.as_ref() else {
                return false;
            };
            let Expr::Name(item) = &clause.target else {
                return false;
            };
            let base = match argument {
                Expr::Attribute(field) => field.value.as_ref(),
                other => other,
            };
            return self.local_iterable(&clause.iter)
                && clause.ifs.is_empty()
                && map.arguments.keywords.is_empty()
                && matches!(base, Expr::Name(n) if n.id == item.id)
                && matches!(map.func.as_ref(), Expr::Name(n)
                    if n.id != item.id && !self.locals.contains(n.id.as_str()));
        }
        if self.builtin(&call.func, "any") || self.builtin(&call.func, "all") {
            if !rest.is_empty() {
                return false;
            }
            if let Expr::Name(source) = &clause.iter {
                if !self.locals.contains(source.id.as_str()) {
                    return false;
                }
                // A type test can select one of two local functions. Both
                // the test and the closures must stay on the same side.
                if self.tests_item_type(generator, clause) {
                    return self
                        .type_test
                        .replace((call.range(), source.id.as_str()))
                        .is_none();
                }
                // A temporary predicate can read other bindings on each
                // iteration. Keep the call where it is, but don't reject
                // work elsewhere. The builtin never retains the generator.
                if generator.elt.is_call_expr()
                    && clause.ifs.is_empty()
                    && !super::mutation::has_write(&generator.elt)
                    && !has_scope_or_assignment(&generator.elt)
                {
                    self.captures.push(call.range());
                    return true;
                }
                return false;
            }
            // A call producing the iterable is eager. Only the per-item
            // comparison runs later, and it must have no outside reads.
            if clause.iter.is_call_expr() {
                return generator.elt.is_compare_expr()
                    && simple_reads(generator, clause, None)
                    && !has_scope_or_assignment(&clause.iter);
            }
            let alternatives = match &clause.iter {
                Expr::List(l) => &l.elts,
                Expr::Tuple(t) => &t.elts,
                _ => return false,
            };
            return alternatives.iter().all(Expr::is_literal_expr)
                && simple_reads(generator, clause, Some(&self.locals));
        }
        // next consumes the temporary generator directly. A literal fallback
        // cannot change any bindings between creating it and reading the match.
        let first_match = self.builtin(&call.func, "next");
        if first_match {
            if !(rest.is_empty() || matches!(rest, [default] if default.is_literal_expr()))
                || !self.local_iterable(&clause.iter)
            {
                return false;
            }
        } else {
            let direct = self.builtin(&call.func, "min")
                || self.builtin(&call.func, "max")
                || matches!(call.func.as_ref(), Expr::Attribute(attr)
                    if attr.attr.as_str() == "join" && attr.value.is_string_literal_expr());
            if !direct || !rest.is_empty() || !clause.iter.is_name_expr() {
                return false;
            }
        }
        let locals = first_match.then_some(&self.locals);
        simple_reads(generator, clause, locals)
    }

    pub(super) fn builtin(&self, func: &Expr, name: &str) -> bool {
        matches!(func, Expr::Name(n) if n.id.as_str() == name) && !self.shadowed.contains(name)
    }

    /// Both iterables come from the same local. Keep the two slices,
    /// their concatenation and the zip call exactly where they were.
    fn paired_slices(&self, value: &Expr) -> bool {
        let Expr::Call(zip) = value else { return false };
        let [Expr::Name(items), Expr::BinOp(pair)] = zip.arguments.args.as_ref() else {
            return false;
        };
        self.builtin(&zip.func, "zip")
            && zip.arguments.keywords.is_empty()
            && self.locals.contains(items.id.as_str())
            && pair.op == ruff_python_ast::Operator::Add
            && [&pair.left, &pair.right].iter().all(|side| {
                matches!(side.as_ref(), Expr::Subscript(s)
                    if matches!(s.value.as_ref(), Expr::Name(n) if n.id == items.id)
                    && matches!(s.slice.as_ref(), Expr::Slice(bounds)
                        if [&bounds.lower, &bounds.upper, &bounds.step].iter()
                            .all(|x| x.as_deref().is_none_or(Expr::is_number_literal_expr))))
            })
    }

    fn local_iterable(&self, iterable: &Expr) -> bool {
        let local = |expr: &Expr| matches!(expr, Expr::Name(name) if self.locals.contains(name.id.as_str()));
        match iterable {
            Expr::Call(zip) if self.builtin(&zip.func, "zip") => {
                let strict = match zip.arguments.keywords.as_ref() {
                    [] => true,
                    [kw] => {
                        kw.arg
                            .as_ref()
                            .is_some_and(|name| name.as_str() == "strict")
                            && matches!(kw.value, Expr::BooleanLiteral(_))
                    }
                    _ => false,
                };
                strict && !zip.arguments.args.is_empty() && zip.arguments.args.iter().all(local)
            }
            expr => local(expr),
        }
    }
}

impl<'a> Visitor<'a> for ScopeBarriers<'a> {
    fn visit_comprehension(&mut self, clause: &'a Comprehension) {
        // An indexed or attribute store reads and mutates an outside object.
        // The rules for smaller ranges take every comprehension to be pure.
        self.stores_items |= !local_target(&clause.target);
        visitor::walk_comprehension(self, clause);
    }

    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if let Stmt::With(node) = stmt {
            self.blocked |= node.is_async;
            self.contexts.push(stmt.range());
        }
        if let Stmt::FunctionDef(definition) = stmt {
            self.definitions.push(stmt.range());
            // Include decorators, defaults and annotations. Conservatively
            // reserve even a homonym local to the nested function.
            let mut syntax = Syntax {
                nested_scope: true,
                ..Syntax::default()
            };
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
            Expr::Call(sort)
                if self.builtin(&sort.func, "sorted")
                    && super::dispatch::sorted_input(sort).is_some() => {}
            Expr::Call(call)
                if super::products::collects(call, self)
                    && !self
                        .definitions
                        .iter()
                        .any(|r| r.contains_range(call.range())) =>
            {
                // An eager collection constrains only the operation that
                // moves it. Separate calls may surround independent work.
                self.collected.push(call.range());
                // Only the outer generator is known to finish here.
                visitor::walk_expr(self, &call.arguments.args[0]);
            }
            Expr::Lambda(callback) => {
                self.lambdas.record(callback);
                if let Some(parameters) = &callback.parameters {
                    self.visit_parameters(parameters);
                }
            }
            // List expansion exhausts this generator in place. Its outer
            // iterable is evaluated immediately in the enclosing scope.
            Expr::List(list) => {
                for item in &list.elts {
                    self.visit_expr(expanded_iterable(item).unwrap_or(item));
                }
            }
            Expr::Generator(g)
                if self.definitions.iter().any(|r| r.contains_range(g.range()))
                    && independent_iterable(g).is_some() => {}
            // A custom consumer may defer iteration. Only move it with the
            // complete record builder, and only if no local is read later.
            Expr::Call(call)
                if call.func.is_name_expr()
                    && call.arguments.keywords.is_empty()
                    && matches!(call.arguments.args.as_ref(), [Expr::Generator(g)]
                    if independent_iterable(g).is_some())
                    && !self
                        .definitions
                        .iter()
                        .any(|r| r.contains_range(call.range())) =>
            {
                self.blocked |= self.custom_generator.replace(call.range()).is_some();
            }
            Expr::Generator(_) => self.blocked = true,
            _ => visitor::walk_expr(self, expr),
        }
    }
}

fn has_scope_or_assignment(expr: &Expr) -> bool {
    ruff_python_ast::helpers::any_over_expr(expr, |e| {
        matches!(
            e,
            Expr::Named(_)
                | Expr::Generator(_)
                | Expr::Lambda(_)
                | Expr::ListComp(_)
                | Expr::SetComp(_)
                | Expr::DictComp(_)
        )
    })
}

fn local_target(target: &Expr) -> bool {
    match target {
        Expr::Name(_) => true,
        Expr::Tuple(tuple) => tuple.elts.iter().all(local_target),
        Expr::List(list) => list.elts.iter().all(local_target),
        Expr::Starred(starred) => local_target(&starred.value),
        _ => false,
    }
}

fn expanded_iterable(item: &Expr) -> Option<&Expr> {
    let generator = item.as_starred_expr()?.value.as_generator_expr()?;
    let source = iteration_source(generator)?;
    match source {
        Expr::Name(_) => Some(source),
        Expr::Attribute(a) if a.value.is_name_expr() => Some(source),
        _ => None,
    }
}

pub(super) fn independent_iterable(generator: &ExprGenerator) -> Option<&Expr> {
    iteration_source(generator).filter(|iter| iter.is_name_expr())
}

/// When all delayed reads refer to iteration variables, only the iterable
/// can capture a binding outside the generator.
pub(super) fn iteration_source(generator: &ExprGenerator) -> Option<&Expr> {
    let [clause] = generator.generators.as_slice() else {
        return None;
    };
    (!clause.is_async && simple_target(&clause.target) && simple_reads(generator, clause, None))
        .then_some(&clause.iter)
}

pub(super) fn simple_target(target: &Expr) -> bool {
    match target {
        Expr::Name(_) => true,
        Expr::Tuple(tuple) => tuple.elts.iter().all(simple_target),
        _ => false,
    }
}

struct DelayedReads<'a> {
    targets: HashSet<&'a str>,
    locals: Option<&'a HashSet<&'a str>>,
    valid: bool,
}

impl<'a> Visitor<'a> for DelayedReads<'_> {
    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Name(name) => {
                let id = name.id.as_str();
                self.valid &= name.ctx.is_load()
                    && (self.targets.contains(id)
                        || self.locals.is_some_and(|locals| locals.contains(id)));
            }
            Expr::Generator(_)
            | Expr::ListComp(_)
            | Expr::SetComp(_)
            | Expr::DictComp(_)
            | Expr::Named(_)
            | Expr::Lambda(_) => self.valid = false,
            _ => visitor::walk_expr(self, expr),
        }
    }
}

// Only the element and filters run later. Comprehension targets stay
// private, while the normal dataflow analysis tracks any local reads.
fn simple_reads(
    generator: &ExprGenerator,
    clause: &Comprehension,
    locals: Option<&HashSet<&str>>,
) -> bool {
    let mut target = Syntax::default();
    target.visit_expr(&clause.target);
    let mut delayed = DelayedReads {
        targets: target.bound,
        locals,
        valid: true,
    };
    delayed.visit_expr(&generator.elt);
    for condition in &clause.ifs {
        delayed.visit_expr(condition);
    }
    delayed.valid
}
