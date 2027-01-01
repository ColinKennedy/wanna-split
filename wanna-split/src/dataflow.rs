//! Trace how a function uses its local variables, along every path through it.

use std::collections::HashMap;
use std::ops::Range;

use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{
    Alias, BoolOp, CmpOp, Comprehension, ExceptHandler, Expr, ExprCall, ExprContext, Parameters,
    Pattern, Stmt, StmtClassDef, StmtFor, StmtFunctionDef, StmtIf, StmtMatch, StmtTry, StmtWhile,
    StmtWith, UnaryOp,
};
use ruff_text_size::{Ranged, TextRange, TextSize};

use crate::cleanup::{find_self_cleaning, SelfCleaning};
use crate::functions::{imported_name, skip_docstring};
use crate::graph::{Event, NameSet, Route, Step, Value};
use crate::words;

/// A statement which can only move together with the code that it acts on.
#[derive(Debug, Clone, Copy)]
pub struct Anchor {
    /// Where the statement is.
    pub offset: TextSize,
    /// The loop that `break` or `continue` acts on. Anything else acts on the function.
    pub target: Option<TextRange>,
}

/// Statements which run one after another.
#[derive(Debug, Clone)]
pub struct Block {
    /// Every statement, in order.
    pub statements: Vec<Statement>,
}

/// A statement's place in the source code.
#[derive(Debug, Clone)]
pub struct Statement {
    /// Everything in the statement, including any indented body.
    pub range: TextRange,
    /// Whether the statement has an indented body, such as `for` and `with`.
    pub is_compound: bool,
    /// The steps of this statement. Code in a `finally` has steps for each way
    /// to get there, because where it goes next depends on that.
    pub steps: Vec<Range<usize>>,
}

/// How values and control move through one function.
#[derive(Debug, Default)]
pub struct Dataflow {
    /// Every step of the function. The last one is the end of the function.
    pub steps: Vec<Step>,
    /// The variables. A `NameSet` has positions in this list.
    pub names: Vec<String>,
    /// The function's own parameters.
    pub parameters: NameSet,
    /// The variables that belong to other code because of `global` or `nonlocal`.
    pub shared: NameSet,
    /// The variables that a nested function gives new values with `nonlocal`.
    pub entangled: NameSet,
    /// Every statement which cannot move on its own.
    pub anchors: Vec<Anchor>,
    /// Every group of statements in the function.
    pub blocks: Vec<Block>,
    /// Every object that cleans up when its last variable goes away.
    pub self_cleaning: Vec<SelfCleaning>,
}

/// Trace how values and control move through `function`.
#[must_use]
pub fn trace(function: &StmtFunctionDef) -> Dataflow {
    trace_function(function, false)
}

/// An outline can turn a conditional read into an eager argument. Every
/// context manager can suppress a failure before the argument is bound.
pub(crate) fn trace_for_planning(function: &StmtFunctionDef) -> Dataflow {
    trace_function(function, true)
}

fn trace_function(function: &StmtFunctionDef, contexts_may_suppress: bool) -> Dataflow {
    let mut tracer = Tracer {
        contexts_may_suppress,
        ..Tracer::default()
    };
    tracer.flow.parameters = parameter_names(&function.parameters)
        .iter()
        .map(|name| tracer.find_id(name))
        .collect();
    tracer.add_step(Event::Nothing);
    tracer.visit_block(skip_docstring(&function.body));
    tracer.end_function();
    tracer.flow.self_cleaning = find_self_cleaning(&function.body);

    keep_local_variables(tracer)
}

fn parameter_names(parameters: &Parameters) -> Vec<String> {
    parameters
        .iter()
        .map(|parameter| parameter.name().to_string())
        .collect()
}

/// Forget about names which belong to the module, because any function can use them.
fn keep_local_variables(tracer: Tracer) -> Dataflow {
    let locals = tracer.find_locals();
    let mut flow = tracer.flow;
    let certain = locals.without(&flow.shared).without(&flow.entangled);

    for step in &mut flow.steps {
        match &mut step.event {
            Event::Read(name) | Event::Change(name) if !locals.contains(*name) => {
                step.event = Event::Nothing;
            }
            Event::Capture(names) => *names = names.and(&locals),
            // Another function can change a shared variable at any time.
            Event::NotNone(names) => *names = names.and(&certain),
            Event::Return(value) => {
                if matches!(value, Value::Name(name) if !certain.contains(*name)) {
                    *value = Value::Unknown;
                }
            }
            _ => {}
        }
    }

    flow
}

/// The different ways to leave some code before its end.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Jump {
    Raise,
    Return,
    Break,
    Continue,
}

impl Jump {
    const ALL: [Self; 4] = [Self::Raise, Self::Return, Self::Break, Self::Continue];

    fn route(self) -> Route {
        match self {
            Self::Raise => Route::Raising,
            Self::Return => Route::Returning,
            Self::Break | Self::Continue => Route::Onward,
        }
    }
}

#[derive(Default)]
struct Tracer {
    contexts_may_suppress: bool,
    flow: Dataflow,
    ids: HashMap<String, usize>,
    /// Where each block is in `flow.blocks`, by the start of its first statement.
    block_ids: HashMap<TextSize, usize>,
    /// The steps that are done and carry on with whatever step is added next.
    open: Vec<usize>,
    /// The steps that leave early, until the code that they lead to is found.
    jumps: Vec<(Jump, usize)>,
    /// How many `try` statements could notice an error here.
    tries: usize,
    loops: Vec<TextRange>,
    /// Names which belong to a comprehension or a lambda, not to the function.
    hidden: Vec<String>,
    globals: NameSet,
    /// Lambdas and generators that are certain to be done when their call is.
    finished: Vec<TextRange>,
    /// Whether the current statement has another one after it, in the same block.
    is_followed: bool,
}

impl Tracer {
    fn find_id(&mut self, name: &str) -> usize {
        if let Some(id) = self.ids.get(name) {
            return *id;
        }

        let id = self.flow.names.len();
        self.flow.names.push(name.to_string());
        self.ids.insert(name.to_string(), id);

        id
    }

    fn find_locals(&self) -> NameSet {
        let mut locals = self.flow.parameters.clone();

        for step in &self.flow.steps {
            if let Event::Write(name) = step.event {
                locals.insert(name);
            }
        }

        locals.without(&self.globals)
    }

    fn add_step(&mut self, event: Event) -> usize {
        let index = self.flow.steps.len();
        self.flow.steps.push(Step {
            event,
            next: Vec::new(),
        });

        for from in std::mem::take(&mut self.open) {
            self.flow.steps[from].next.push((index, Route::Onward));
        }

        self.open.push(index);

        index
    }

    /// Add a step where an error can happen, which is almost anywhere.
    fn add_risky_step(&mut self, event: Event) {
        let index = self.add_step(event);

        if self.tries > 0 {
            self.jumps.push((Jump::Raise, index));
        }
    }

    /// Start over at a new step, which only the steps in `from` lead to.
    fn land(&mut self, from: &[usize], route: Route) {
        self.open.clear();
        let index = self.add_step(Event::Nothing);

        for step in from {
            self.flow.steps[*step].next.push((index, route));
        }
    }

    fn jump(&mut self, jump: Jump) {
        let open = std::mem::take(&mut self.open);

        if jump != Jump::Raise || self.tries > 0 {
            self.jumps.extend(open.into_iter().map(|from| (jump, from)));
        }
    }

    /// Take the steps that leave with `kind`, out of those added since `first`.
    fn take_jumps(&mut self, first: usize, kind: Jump) -> Vec<usize> {
        let (taken, kept): (Vec<_>, Vec<_>) = self
            .jumps
            .split_off(first)
            .into_iter()
            .partition(|(jump, _)| *jump == kind);
        self.jumps.extend(kept);

        taken.into_iter().map(|(_, from)| from).collect()
    }

    fn end_function(&mut self) {
        let end = self.add_step(Event::Nothing);

        for from in self.take_jumps(0, Jump::Return) {
            self.flow.steps[from].next.push((end, Route::Returning));
        }
    }

    fn record(&mut self, name: &str, event: fn(usize) -> Event) {
        if !self.hidden.iter().any(|hidden| hidden == name) {
            let id = self.find_id(name);
            self.add_risky_step(event(id));
        }
    }

    /// Record a new value for `name`, and whether finding that value `can_fail`.
    fn record_write(&mut self, name: &str, can_fail: bool) {
        // An error can happen before the variable is written but not by writing it.
        if can_fail {
            self.add_risky_step(Event::Nothing);
        }

        let id = self.find_id(name);
        self.add_step(Event::Write(id));
    }

    /// Record the change to `names` in `names.add(name)` or `names[0] = name`.
    fn record_change(&mut self, expr: &Expr) {
        match expr {
            Expr::Name(name) => self.record(&name.id, Event::Change),
            Expr::Attribute(node) => self.record_change(&node.value),
            Expr::Subscript(node) => self.record_change(&node.value),
            _ => {}
        }
    }

    fn record_not_none(&mut self, names: NameSet) {
        if !names.is_empty() {
            self.add_step(Event::NotNone(names));
        }
    }

    fn visit_block(&mut self, body: &[Stmt]) {
        let Some(first) = body.first() else {
            return;
        };
        let block = *self
            .block_ids
            .entry(first.range().start())
            .or_insert_with(|| {
                self.flow.blocks.push(Block {
                    statements: body.iter().map(describe_statement).collect(),
                });

                self.flow.blocks.len() - 1
            });

        for (index, stmt) in body.iter().enumerate() {
            let start = self.flow.steps.len();
            self.add_step(Event::Nothing);
            self.is_followed = index + 1 < body.len();
            self.visit_stmt(stmt);
            let steps = start..self.flow.steps.len();
            self.flow.blocks[block].statements[index].steps.push(steps);
        }
    }

    /// Visit something that might not run, such as the end of `a and b`.
    fn visit_maybe(&mut self, visit: impl FnOnce(&mut Self)) {
        let skipped = self.open.clone();
        visit(self);
        self.open.extend(skipped);
    }

    fn visit_with_hidden(&mut self, names: Vec<String>, visit: impl FnOnce(&mut Self)) {
        let count = self.hidden.len();
        self.hidden.extend(names);
        visit(self);
        self.hidden.truncate(count);
    }

    /// A nested function only reads from the function around it.
    fn visit_nested_function(&mut self, function: &StmtFunctionDef) {
        for decorator in &function.decorator_list {
            self.visit_decorator(decorator);
        }

        // The defaults are values from the function around it too.
        self.visit_parameters(&function.parameters);

        if let Some(returns) = &function.returns {
            self.visit_annotation(returns);
        }

        let mut nested = Tracer::default();
        nested.flow.parameters = parameter_names(&function.parameters)
            .iter()
            .map(|name| nested.find_id(name))
            .collect();
        nested.visit_block(skip_docstring(&function.body));
        let locals = nested.find_locals().without(&nested.flow.shared);
        self.record_nested(&nested, &locals, &function.name);
        self.record_write(&function.name, true);
        self.record_own_capture(&nested, &locals, &function.name);
    }

    fn visit_class(&mut self, class: &StmtClassDef) {
        for decorator in &class.decorator_list {
            self.visit_decorator(decorator);
        }

        if let Some(arguments) = &class.arguments {
            self.visit_arguments(arguments);
        }

        // The methods of a class cannot see its variables, so any name in here
        // might come from the function.
        let mut nested = Tracer::default();
        nested.visit_block(&class.body);
        self.record_nested(&nested, &NameSet::default(), &class.name);
        self.record_write(&class.name, true);
        self.record_own_capture(&nested, &NameSet::default(), &class.name);
    }

    /// Record that code which refers to itself notices when its name is replaced,
    /// as in `visit = cache(visit)`.
    fn record_own_capture(&mut self, nested: &Tracer, locals: &NameSet, own_name: &str) {
        let refers_to_itself = nested.flow.steps.iter().any(|step| {
            matches!(step.event, Event::Read(name)
                if !locals.contains(name) && nested.flow.names[name] == own_name)
        });

        if refers_to_itself {
            let id = self.find_id(own_name);
            self.add_step(Event::Capture([id].into_iter().collect()));
        }
    }

    /// Record what the code in `nested` uses from the function around it.
    fn record_nested(&mut self, nested: &Tracer, locals: &NameSet, own_name: &str) {
        let start = self.flow.steps.len();

        for step in &nested.flow.steps {
            if let Event::Read(name) = step.event {
                // A function that calls itself needs nothing from outside to do so.
                if !locals.contains(name) && nested.flow.names[name] != own_name {
                    self.record(&nested.flow.names[name], Event::Read);
                }
            }
        }

        self.record_capture(start);
        let mut changed = nested.flow.shared.without(&nested.globals);
        changed.extend(&nested.flow.entangled.without(locals));

        for name in changed.iter() {
            let id = self.find_id(&nested.flow.names[name]);
            self.flow.entangled.insert(id);
            self.add_step(Event::Capture([id].into_iter().collect()));
        }
    }

    /// Record that everything read since the step at `start` can be read again later.
    fn record_capture(&mut self, start: usize) {
        let names: NameSet = self.flow.steps[start..]
            .iter()
            .filter_map(|step| match step.event {
                Event::Read(name) => Some(name),
                _ => None,
            })
            .collect();

        if !names.is_empty() {
            self.add_step(Event::Capture(names));
        }
    }

    /// Visit code that runs later, unless its call is known to finish it.
    fn visit_delayed(&mut self, range: TextRange, visit: impl FnOnce(&mut Self)) {
        let start = self.flow.steps.len();
        self.visit_maybe(visit);

        if !self.finished.contains(&range) {
            self.record_capture(start);
            // A generator can still write `last` in `(last := item)` much later.
            for index in start..self.flow.steps.len() {
                if let Event::Write(name) = self.flow.steps[index].event {
                    self.flow.entangled.insert(name);
                }
            }
        }
    }

    fn visit_if(&mut self, node: &StmtIf) {
        let mut ends = Vec::new();
        let first = (Some(node.test.as_ref()), &node.body);
        let others = node
            .elif_else_clauses
            .iter()
            .map(|clause| (clause.test.as_ref(), &clause.body));

        for (test, body) in std::iter::once(first).chain(others) {
            let mut failed = Vec::new();

            if let Some(test) = test {
                self.visit_expr(test);
                failed.clone_from(&self.open);
                self.record_proof(test, true);
            }

            self.visit_block(body);
            ends.append(&mut self.open);
            self.open = failed;

            if let Some(test) = test {
                if !self.open.is_empty() {
                    self.record_proof(test, false);
                }
            }
        }

        self.open.append(&mut ends);
    }

    /// Record which variables cannot be `None` when `test` was true, or false.
    fn record_proof(&mut self, test: &Expr, is_true: bool) {
        let names = self.find_not_none(test, is_true);
        self.record_not_none(names);
    }

    fn find_not_none(&mut self, test: &Expr, is_true: bool) -> NameSet {
        match test {
            Expr::Name(name) if is_true => [self.find_id(&name.id)].into_iter().collect(),
            Expr::Named(named) => self.find_not_none(&named.target, is_true),
            Expr::UnaryOp(node) if node.op == UnaryOp::Not => {
                self.find_not_none(&node.operand, !is_true)
            }
            Expr::BoolOp(node) if (node.op == BoolOp::And) == is_true => {
                // A later part could replace a variable that an earlier one checked.
                if node.values[1..].iter().any(has_assignment) {
                    return NameSet::default();
                }

                let mut names = NameSet::default();

                for value in &node.values {
                    names.extend(&self.find_not_none(value, is_true));
                }

                names
            }
            Expr::Compare(node) => match (node.ops.as_ref(), node.comparators.as_ref()) {
                ([CmpOp::IsNot], [Expr::NoneLiteral(_)]) if is_true => {
                    self.find_compared(&node.left)
                }
                ([CmpOp::Is], [Expr::NoneLiteral(_)]) if !is_true => self.find_compared(&node.left),
                _ => NameSet::default(),
            },
            _ => NameSet::default(),
        }
    }

    fn find_compared(&mut self, expr: &Expr) -> NameSet {
        match expr {
            Expr::Name(name) => [self.find_id(&name.id)].into_iter().collect(),
            Expr::Named(named) => self.find_compared(&named.target),
            _ => NameSet::default(),
        }
    }

    fn describe_value(&mut self, value: Option<&Expr>) -> Value {
        match value {
            Some(Expr::Name(name)) => Value::Name(self.find_id(&name.id)),
            Some(value) if is_never_none(value) => Value::NeverNone,
            _ => Value::Unknown,
        }
    }

    fn visit_for(&mut self, node: &StmtFor) {
        self.visit_expr(&node.iter);
        self.await_if(node.is_async);
        self.add_risky_step(Event::Nothing);
        let head = self.open.clone();
        self.visit_expr(&node.target);
        self.visit_loop_body(node.range, &node.body, head[0], head.clone(), &node.orelse);
    }

    fn visit_while(&mut self, node: &StmtWhile) {
        let head = self.add_step(Event::Nothing);
        self.visit_expr(&node.test);
        let failed = if is_always_true(&node.test) {
            Vec::new()
        } else {
            self.open.clone()
        };
        self.record_proof(&node.test, true);
        self.visit_loop_body(node.range, &node.body, head, failed, &node.orelse);
    }

    /// Visit a loop which starts over at `head` and is over after `done`.
    fn visit_loop_body(
        &mut self,
        range: TextRange,
        body: &[Stmt],
        head: usize,
        done: Vec<usize>,
        orelse: &[Stmt],
    ) {
        let first = self.jumps.len();
        self.loops.push(range);
        self.visit_block(body);
        self.loops.pop();

        let mut again = std::mem::replace(&mut self.open, done);
        again.extend(self.take_jumps(first, Jump::Continue));

        for from in again {
            self.flow.steps[from].next.push((head, Route::Onward));
        }

        let broken = self.take_jumps(first, Jump::Break);
        self.visit_block(orelse);
        self.open.extend(broken);
    }

    fn visit_with(&mut self, node: &StmtWith) {
        let is_followed = self.is_followed;
        let first = self.jumps.len();
        self.tries += 1;

        for item in &node.items {
            self.visit_with_item(item);
            self.await_if(node.is_async);
            self.add_risky_step(Event::Nothing);
        }

        self.visit_block(&node.body);
        self.tries -= 1;
        self.await_if(node.is_async);

        let mut ends = std::mem::take(&mut self.open);
        let raised = self.take_jumps(first, Jump::Raise);
        // If the body never gets to its end then code after it would be pointless,
        // unless `with` hides errors.
        let hides_errors = self.contexts_may_suppress
            || node
                .items
                .iter()
                .any(|item| is_suppressing(&item.context_expr))
            || (is_followed && ends.is_empty());

        if hides_errors {
            self.land(&raised, Route::Raising);
            ends.extend_from_slice(&self.open);
        } else {
            self.open = raised;
        }

        // Some errors can still get out, because `with` rarely hides every kind.
        self.jump(Jump::Raise);

        self.open = ends;
    }

    fn await_if(&mut self, is_async: bool) {
        if is_async && !self.open.is_empty() {
            self.add_risky_step(Event::Await);
        }
    }

    fn visit_match(&mut self, node: &StmtMatch) {
        self.visit_expr(&node.subject);
        let mut ends = Vec::new();

        for case in &node.cases {
            self.add_risky_step(Event::Nothing);
            let mut failed = if case.pattern.is_irrefutable() {
                Vec::new()
            } else {
                self.open.clone()
            };
            self.visit_pattern(&case.pattern);

            if let Some(guard) = &case.guard {
                self.visit_expr(guard);
                failed.extend_from_slice(&self.open);
                self.record_proof(guard, true);
            }

            self.visit_block(&case.body);
            ends.append(&mut self.open);
            self.open = failed;
        }

        self.open.append(&mut ends);
    }

    fn visit_try(&mut self, node: &StmtTry) {
        let first = self.jumps.len();
        let has_finally = !node.finalbody.is_empty();
        self.tries += usize::from(has_finally);

        self.tries += 1;
        self.visit_block(&node.body);
        self.tries -= 1;
        let raised = self.take_jumps(first, Jump::Raise);

        self.visit_block(&node.orelse);
        let mut ends = std::mem::take(&mut self.open);

        self.land(&raised, Route::Raising);

        for handler in &node.handlers {
            let ExceptHandler::ExceptHandler(details) = handler;

            if let Some(kind) = &details.type_ {
                self.visit_expr(kind);
            }

            let mut unmatched = self.open.clone();

            if let Some(name) = &details.name {
                self.record_write(name, true);
            }

            let left = self.jumps.len();
            self.visit_block(&details.body);

            if let Some(name) = &details.name {
                self.expire_on_jumps(left, name);
            }

            if let Some(name) = details.name.as_ref().filter(|_| !self.open.is_empty()) {
                let id = self.find_id(name);
                self.add_step(Event::Expire(id));
            }

            if details.type_.is_none() {
                unmatched.clear();
            }

            if node.is_star {
                // Several handlers can run for one error.
                unmatched.extend_from_slice(&self.open);
            }

            ends.append(&mut self.open);
            self.open = unmatched;
        }

        // Nothing here caught the error.
        self.jump(Jump::Raise);
        self.open = ends;

        if has_finally {
            self.tries -= 1;
            self.visit_finally(first, &node.finalbody);
        }
    }

    /// End `name` for the jumps since `first`, which leave its `except ... as` early.
    fn expire_on_jumps(&mut self, first: usize, name: &str) {
        let id = self.find_id(name);
        let open = std::mem::take(&mut self.open);

        for kind in Jump::ALL {
            let from = self.take_jumps(first, kind);

            if !from.is_empty() {
                self.land(&from, kind.route());
                self.add_step(Event::Expire(id));
                self.jump(kind);
            }
        }

        self.open = open;
    }

    /// Visit `body` once for each way to reach it, since it then goes on that way.
    fn visit_finally(&mut self, first: usize, body: &[Stmt]) {
        let jumps = self.jumps.split_off(first);
        self.add_step(Event::Nothing);
        self.visit_block(body);
        let ends = std::mem::take(&mut self.open);

        for kind in Jump::ALL {
            let from: Vec<_> = jumps
                .iter()
                .filter(|(jump, _)| *jump == kind)
                .map(|(_, from)| *from)
                .collect();

            if from.is_empty() {
                continue;
            }

            self.land(&from, kind.route());
            self.visit_block(body);

            if !self.open.is_empty() {
                self.add_step(Event::Nothing);
                self.jump(kind);
            }
        }

        self.open = ends;
    }

    fn visit_comprehension(
        &mut self,
        range: Option<TextRange>,
        generators: &[Comprehension],
        results: &[&Expr],
    ) {
        // The first loop runs over a value from outside of the comprehension.
        if let Some(first) = generators.first() {
            self.visit_expr(&first.iter);
        }

        let visit = |tracer: &mut Self| {
            tracer.visit_with_hidden(target_names(generators), |tracer| {
                for (index, generator) in generators.iter().enumerate() {
                    if index > 0 {
                        tracer.visit_expr(&generator.iter);
                    }

                    tracer.await_if(generator.is_async);
                    tracer.visit_outside_targets(&generator.target);

                    for condition in &generator.ifs {
                        tracer.visit_expr(condition);
                    }
                }

                for result in results {
                    tracer.visit_expr(result);
                }
            });
        };

        match range {
            Some(range) => self.visit_delayed(range, visit),
            None => self.visit_maybe(visit),
        }
    }

    /// Trace the objects that a comprehension stores its items in.
    fn visit_outside_targets(&mut self, target: &Expr) {
        match target {
            Expr::Name(_) => {}
            Expr::Tuple(node) => node
                .elts
                .iter()
                .for_each(|it| self.visit_outside_targets(it)),
            Expr::List(node) => node
                .elts
                .iter()
                .for_each(|it| self.visit_outside_targets(it)),
            Expr::Starred(node) => self.visit_outside_targets(&node.value),
            _ => self.visit_expr(target),
        }
    }

    fn anchor(&mut self, stmt: &impl Ranged, target: Option<TextRange>) {
        self.flow.anchors.push(Anchor {
            offset: stmt.range().start(),
            target,
        });
    }
}

fn describe_statement(stmt: &Stmt) -> Statement {
    Statement {
        range: stmt.range(),
        is_compound: matches!(
            stmt,
            Stmt::For(_)
                | Stmt::While(_)
                | Stmt::If(_)
                | Stmt::With(_)
                | Stmt::Try(_)
                | Stmt::Match(_)
        ),
        steps: Vec::new(),
    }
}

/// Check if `with` hides errors for this value, such as `contextlib.suppress(KeyError)`.
fn is_suppressing(expr: &Expr) -> bool {
    let Expr::Call(call) = expr else {
        return false;
    };
    let name = match call.func.as_ref() {
        Expr::Name(name) => name.id.as_str(),
        Expr::Attribute(attribute) => attribute.attr.as_str(),
        _ => return false,
    };

    words::split_identifier(name)
        .iter()
        .any(|word| word == "suppress" || word == "raises")
}

/// Check if a call is done with the functions it was given once it returns.
fn is_calling_functions_now(call: &ExprCall) -> bool {
    match call.func.as_ref() {
        Expr::Name(name) => matches!(name.id.as_str(), "sorted" | "min" | "max"),
        Expr::Attribute(attribute) => attribute.attr.as_str() == "sort",
        _ => false,
    }
}

/// Check if a call uses up a generator before it returns. Anything else, such as
/// `chain`, may hold on to the generator and read its variables later.
fn is_using_up_generators(call: &ExprCall) -> bool {
    match call.func.as_ref() {
        Expr::Name(name) => matches!(
            name.id.as_str(),
            "all"
                | "any"
                | "dict"
                | "frozenset"
                | "list"
                | "max"
                | "min"
                | "next"
                | "set"
                | "sorted"
                | "sum"
                | "tuple"
        ),
        Expr::Attribute(attribute) => {
            matches!(attribute.attr.as_str(), "extend" | "join" | "update")
        }
        _ => false,
    }
}

fn is_always_true(expr: &Expr) -> bool {
    match expr {
        Expr::BooleanLiteral(literal) => literal.value,
        Expr::NumberLiteral(literal) => literal.value.as_int().is_some_and(|value| *value == 1),
        _ => false,
    }
}

/// Check if a value can never be `None`, no matter what the rest of the code does.
fn is_never_none(expr: &Expr) -> bool {
    match expr {
        Expr::Named(node) => is_never_none(&node.value),
        Expr::UnaryOp(node) => node.op == UnaryOp::Not,
        Expr::BoolOp(node) => {
            node.op == BoolOp::Or && node.values.last().is_some_and(is_never_none)
        }
        Expr::If(node) => is_never_none(&node.body) && is_never_none(&node.orelse),
        Expr::NoneLiteral(_) => false,
        Expr::FString(_)
        | Expr::TString(_)
        | Expr::List(_)
        | Expr::Set(_)
        | Expr::Dict(_)
        | Expr::Tuple(_)
        | Expr::ListComp(_)
        | Expr::SetComp(_)
        | Expr::DictComp(_)
        | Expr::Generator(_)
        | Expr::Lambda(_) => true,
        _ => expr.is_literal_expr(),
    }
}

/// Check if `expr` gives a variable a value with `:=`.
pub(crate) fn has_assignment(expr: &Expr) -> bool {
    struct Finder(bool);

    impl<'a> Visitor<'a> for Finder {
        fn visit_expr(&mut self, expr: &'a Expr) {
            self.0 |= expr.is_named_expr();
            visitor::walk_expr(self, expr);
        }
    }

    let mut finder = Finder(false);
    finder.visit_expr(expr);

    finder.0
}

impl<'a> Visitor<'a> for Tracer {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::FunctionDef(function) => self.visit_nested_function(function),
            Stmt::ClassDef(class) => self.visit_class(class),
            Stmt::For(node) => self.visit_for(node),
            Stmt::While(node) => self.visit_while(node),
            Stmt::If(node) => self.visit_if(node),
            Stmt::With(node) => self.visit_with(node),
            Stmt::Match(node) => self.visit_match(node),
            Stmt::Try(node) => self.visit_try(node),
            Stmt::Assign(assign) => {
                let can_fail = !assign.value.is_literal_expr();
                self.visit_expr(&assign.value);

                for target in &assign.targets {
                    match target {
                        Expr::Name(name) => self.record_write(&name.id, can_fail),
                        _ => self.visit_expr(target),
                    }
                }

                if let [Expr::Name(name)] = assign.targets.as_slice() {
                    if is_never_none(&assign.value) {
                        let id = self.find_id(&name.id);
                        self.record_not_none([id].into_iter().collect());
                    }
                }
            }
            Stmt::AugAssign(assign) => {
                if let Expr::Name(name) = assign.target.as_ref() {
                    self.record(&name.id, Event::Read);
                }

                visitor::walk_stmt(self, stmt);
            }
            // `name: int` does not give the variable a value.
            Stmt::AnnAssign(assign) if assign.value.is_none() => {}
            Stmt::Expr(statement) => {
                visitor::walk_stmt(self, stmt);
                self.add_risky_step(Event::Nothing);

                // A method whose result is ignored must be there for its side effects.
                if let Expr::Call(call) = statement.value.as_ref() {
                    if let Expr::Attribute(method) = call.func.as_ref() {
                        self.record_change(&method.value);
                    }
                }
            }
            Stmt::Break(_) => {
                self.anchor(stmt, self.loops.last().copied());
                self.jump(Jump::Break);
            }
            Stmt::Continue(_) => {
                self.anchor(stmt, self.loops.last().copied());
                self.jump(Jump::Continue);
            }
            Stmt::Return(node) => {
                visitor::walk_stmt(self, stmt);
                let value = self.describe_value(node.value.as_deref());
                self.add_step(Event::Return(value));
                self.jump(Jump::Return);
            }
            Stmt::Raise(_) => {
                visitor::walk_stmt(self, stmt);
                self.add_step(Event::Raise);
                self.jump(Jump::Raise);
            }
            Stmt::Assert(_) => {
                visitor::walk_stmt(self, stmt);
                self.add_risky_step(Event::Raise);
            }
            Stmt::Global(node) => {
                self.anchor(stmt, None);

                for name in &node.names {
                    let id = self.find_id(name);
                    self.globals.insert(id);
                    self.flow.shared.insert(id);
                }
            }
            Stmt::Nonlocal(node) => {
                self.anchor(stmt, None);

                for name in &node.names {
                    let id = self.find_id(name);
                    self.flow.shared.insert(id);
                }
            }
            _ => visitor::walk_stmt(self, stmt),
        }
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Name(name) => match name.ctx {
                ExprContext::Store => self.record_write(&name.id, true),
                ExprContext::Del => {
                    self.record(&name.id, Event::Read);
                    let id = self.find_id(&name.id);
                    self.add_step(Event::Delete(id));
                }
                _ => self.record(&name.id, Event::Read),
            },
            Expr::Attribute(node) if !node.ctx.is_load() => {
                visitor::walk_expr(self, expr);
                self.record_change(expr);
            }
            Expr::Subscript(node) if !node.ctx.is_load() => {
                visitor::walk_expr(self, expr);
                self.record_change(expr);
            }
            Expr::Named(node) => {
                self.visit_expr(&node.value);
                self.visit_expr(&node.target);
            }
            Expr::BoolOp(node) => {
                self.visit_expr(&node.values[0]);

                for value in &node.values[1..] {
                    self.visit_maybe(|tracer| tracer.visit_expr(value));
                }
            }
            Expr::Compare(node) => {
                self.visit_expr(&node.left);
                self.visit_expr(&node.comparators[0]);

                for value in &node.comparators[1..] {
                    self.visit_maybe(|tracer| tracer.visit_expr(value));
                }
            }
            Expr::If(node) => {
                self.visit_expr(&node.test);
                self.visit_maybe(|tracer| tracer.visit_expr(&node.body));
                self.visit_maybe(|tracer| tracer.visit_expr(&node.orelse));
            }
            Expr::Lambda(lambda) => {
                let mut names = Vec::new();

                if let Some(parameters) = lambda.parameters.as_deref() {
                    self.visit_parameters(parameters);
                    names = parameter_names(parameters);
                }

                self.visit_delayed(lambda.range, |tracer| {
                    tracer.visit_with_hidden(names, |tracer| tracer.visit_expr(&lambda.body));
                });
            }
            Expr::ListComp(node) => self.visit_comprehension(None, &node.generators, &[&node.elt]),
            Expr::SetComp(node) => self.visit_comprehension(None, &node.generators, &[&node.elt]),
            Expr::Generator(node) => {
                self.visit_comprehension(Some(node.range), &node.generators, &[&node.elt]);
            }
            Expr::DictComp(node) => {
                let mut results: Vec<&Expr> = node.key.as_deref().into_iter().collect();
                results.push(&node.value);
                self.visit_comprehension(None, &node.generators, &results);
            }
            Expr::Call(call) => {
                let calls_functions = is_calling_functions_now(call);
                let uses_generators = is_using_up_generators(call);
                let arguments = call.arguments.iter_source_order();
                self.finished.extend(
                    arguments
                        .map(ruff_python_ast::ArgOrKeyword::value)
                        .filter(|value| {
                            (uses_generators && value.is_generator_expr())
                                || (calls_functions && value.is_lambda_expr())
                        })
                        .map(Ranged::range),
                );
                visitor::walk_expr(self, expr);
            }
            Expr::Await(_) => {
                visitor::walk_expr(self, expr);
                self.add_risky_step(Event::Await);
            }
            Expr::Yield(_) | Expr::YieldFrom(_) => {
                visitor::walk_expr(self, expr);
                self.add_risky_step(Event::Nothing);
                self.anchor(expr, None);
            }
            _ => visitor::walk_expr(self, expr),
        }
    }

    fn visit_alias(&mut self, alias: &'a Alias) {
        self.record_write(imported_name(alias), true);
    }

    fn visit_pattern(&mut self, pattern: &'a Pattern) {
        visitor::walk_pattern(self, pattern);
        let name = match pattern {
            Pattern::MatchAs(node) => node.name.as_ref(),
            Pattern::MatchStar(node) => node.name.as_ref(),
            Pattern::MatchMapping(node) => node.rest.as_ref(),
            _ => None,
        };

        if let Some(name) = name {
            self.record_write(name, true);
        }
    }
}

/// List the names that only exist inside of a comprehension.
fn target_names(generators: &[Comprehension]) -> Vec<String> {
    fn add(names: &mut Vec<String>, target: &Expr) {
        match target {
            Expr::Name(name) => names.push(name.id.to_string()),
            Expr::Tuple(node) => node.elts.iter().for_each(|it| add(names, it)),
            Expr::List(node) => node.elts.iter().for_each(|it| add(names, it)),
            Expr::Starred(node) => add(names, &node.value),
            _ => {}
        }
    }

    let mut names = Vec::new();

    for generator in generators {
        add(&mut names, &generator.target);
    }

    names
}
