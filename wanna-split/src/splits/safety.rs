//! Decide whether statements can move into a helper, however useful that is.
use std::collections::HashSet;

use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Expr, ExprCall, Stmt, StmtFunctionDef, WithItem};
use ruff_text_size::{Ranged, TextRange};

use super::{Split, Subject, Uses};
use crate::dataflow::{Dataflow, Statement};
use crate::graph::{Event, NameSet, Route};

/// A `with`, which could hide an error in its body.
struct With {
    range: TextRange,
    /// A plain file lets every error through.
    is_file: bool,
    written: NameSet,
    /// Written here, but maybe without a value if the body fails.
    unsure: NameSet,
    /// The variables that the code after it may read.
    needed: NameSet,
}

/// What ties parts of one function to its own frame.
pub(super) struct Safety {
    /// Code which means something else in another function.
    pinned: Vec<TextRange>,
    withs: Vec<With>,
}

impl Safety {
    /// Look at a whole function. It is `None` if any part of the function
    /// could look up every local variable, so nothing can move.
    pub(super) fn new(
        function: &StmtFunctionDef,
        subject: &Subject,
        enclosing: &HashSet<String>,
    ) -> Option<Self> {
        let own = own_names(subject.flow);
        let mut frame = Frame {
            borrowed: enclosing.iter().map(String::as_str).collect(),
            own: own.iter().map(String::as_str).collect(),
            ..Frame::default()
        };
        frame.borrowed.retain(|name| !frame.own.contains(name));
        frame.visit_body(&function.body);

        let is_inspected = frame.is_inspected || (frame.reads_locals && !frame.pinned.is_empty());

        (!is_inspected).then(|| Self {
            pinned: frame.pinned,
            withs: frame
                .withs
                .iter()
                .map(|(range, is_file)| With::new(subject, *range, *is_file))
                .collect(),
        })
    }

    /// Say if a helper with these inputs and outputs behaves the same.
    ///
    /// `Run::to_split` has already declined a range with a `yield`, `global` or
    /// `nonlocal`, a jump out of the range, an unbound local, or a variable
    /// that a closure or an error handler shares with the code around it.
    /// Whoever suggests the range has to handle `split.returns`.
    pub(super) fn allows(
        &self,
        split: &Split,
        subject: &Subject,
        statements: &[&Statement],
        uses: &[Uses],
    ) -> bool {
        let flow = subject.flow;

        split.unset.is_empty()
            && !split.awaits
            && !self.pinned.iter().any(|at| split.range.contains_range(*at))
            && uses.iter().all(|usage| {
                // `del` only takes the variable away from the helper.
                usage.deleted.without(&usage.expired).iter().all(|name| {
                    !flow.shared.contains(name) && !split.inputs.contains(&flow.names[name])
                })
            })
            // Passing a value reads it at once. The code may only read it on a
            // path that never runs after an error, so leave the choice there.
            && !self.withs.iter().any(|with| {
                with.range.end() <= split.range.start()
                    && with
                        .unsure
                        .iter()
                        .any(|name| split.inputs.contains(&flow.names[name]))
            })
            && self.withs.iter().filter(|with| !with.is_file).all(|with| {
                if split.range.contains_range(with.range) {
                    with.keeps_old_values(split, subject, statements, uses)
                } else if with.range.contains_range(split.range) {
                    writes_last(flow, statements, &with.needed)
                } else {
                    // Older values from the range could survive the `with`.
                    let survivors = with.written.and(&with.needed);

                    uses.iter()
                        .flat_map(|usage| usage.written.and(&survivors).iter().collect::<Vec<_>>())
                        .all(|name| split.outputs.contains(&flow.names[name]))
                }
            })
    }
}

/// Check that an error cannot come after a new value for any of `names`.
///
/// Any `with` could hide the error. The code after it would then see the value,
/// but a helper that raises never hands it over.
fn writes_last(flow: &Dataflow, statements: &[&Statement], names: &NameSet) -> bool {
    let mut has_written = false;

    for statement in statements {
        for step in &flow.steps[statement.steps[0].clone()] {
            match step.event {
                Event::NotNone(_) => {}
                _ if has_written => return false,
                Event::Write(name) => {
                    has_written = names.contains(name);
                    // The next turn of a loop could fail.
                    if has_written && statement.is_compound {
                        return false;
                    }
                }
                _ => {}
            }
        }
    }

    true
}

impl With {
    fn new(subject: &Subject, range: TextRange, is_file: bool) -> Self {
        let mut with = Self {
            range,
            is_file,
            written: NameSet::default(),
            unsure: NameSet::default(),
            needed: NameSet::default(),
        };
        let statements = subject.flow.blocks.iter().flat_map(|b| &b.statements);

        for steps in statements
            .filter(|statement| statement.range == range)
            .flat_map(|statement| &statement.steps)
        {
            // A body that always returns only gets to the next step after an error.
            let mut exits = vec![steps.end];

            for step in &subject.flow.steps[steps.clone()] {
                if let Event::Write(name) = step.event {
                    with.written.insert(name);
                }

                exits.extend(
                    step.next
                        .iter()
                        .filter(|(next, route)| *route == Route::Onward && !steps.contains(next))
                        .map(|(next, _)| *next),
                );
            }

            if let Some(known) = &subject.known[steps.start] {
                with.unsure.extend(&with.written.without(&known.written));
            }

            for names in exits.iter().filter_map(|next| subject.needed.get(*next)) {
                with.needed.extend(names);
            }
        }

        with
    }

    /// Check that the helper knows the old value of anything that this `with`
    /// fails to replace.
    fn keeps_old_values(
        &self,
        split: &Split,
        subject: &Subject,
        statements: &[&Statement],
        uses: &[Uses],
    ) -> bool {
        let mut at_risk = self.written.and(&self.needed);

        for (statement, usage) in statements.iter().zip(uses) {
            if statement.range.end() > self.range.start() {
                break;
            }

            if !statement.is_compound {
                at_risk = at_risk.without(&usage.written);
            }
        }

        let has_old_value = |name| {
            statements[0].steps.iter().any(|steps| {
                subject.known[steps.start]
                    .as_ref()
                    .is_some_and(|known| known.maybe_written.contains(name))
            })
        };

        let passed: NameSet = at_risk
            .iter()
            .filter(|name| split.inputs.contains(&subject.flow.names[*name]))
            .collect();
        let is_safe = !at_risk.without(&passed).iter().any(has_old_value);

        is_safe
    }
}

/// Get the names that belong to a function instead of the code around it.
pub(super) fn own_names(flow: &Dataflow) -> HashSet<String> {
    let mut names = flow.parameters.clone();

    for step in &flow.steps {
        if let Event::Write(name) = step.event {
            names.insert(name);
        }
    }

    names
        .without(&flow.shared)
        .iter()
        .map(|name| flow.names[name].clone())
        .collect()
}

/// Find the code that depends on the frame which runs it.
#[derive(Default)]
struct Frame<'a> {
    /// Whether something here can look up every local variable by name.
    is_inspected: bool,
    /// Whether something here reads `f_locals`, which may be of another frame.
    reads_locals: bool,
    pinned: Vec<TextRange>,
    /// Every `with`, and whether it only opens a file.
    withs: Vec<(TextRange, bool)>,
    own: HashSet<&'a str>,
    /// Variables of a function around this one, which a helper cannot see.
    borrowed: HashSet<&'a str>,
    /// How many nested classes this is in. Each has a `super()` of its own.
    classes: usize,
}

impl Frame<'_> {
    fn is_builtin(&self, call: &ExprCall, names: &[&str]) -> bool {
        matches!(call.func.as_ref(), Expr::Name(name)
            if names.contains(&name.id.as_str()) && !self.own.contains(name.id.as_str()))
    }
}

/// Check if a call looks at the functions that called it, by counting them.
pub(super) fn counts_callers(call: &ExprCall) -> bool {
    let name = match call.func.as_ref() {
        Expr::Name(name) => name.id.as_str(),
        Expr::Attribute(attribute) => attribute.attr.as_str(),
        _ => "",
    };
    // Other functions called `warn` may take three values of any kind.
    let is_level = |argument: &Expr| {
        argument.is_number_literal_expr()
            || matches!(call.func.as_ref(), Expr::Attribute(attribute)
                if matches!(attribute.value.as_ref(), Expr::Name(module) if module.id == "warnings"))
    };

    matches!(
        name,
        "_getframe" | "_getframemodulename" | "currentframe" | "extract_stack"
    ) || (name == "warn" && call.arguments.args.get(2).is_some_and(is_level))
        || call.arguments.find_keyword("stacklevel").is_some()
}

impl<'a> Visitor<'a> for Frame<'_> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if let Stmt::With(node) = stmt {
            let is_file = |item: &WithItem| matches!(&item.context_expr, Expr::Call(call) if self.is_builtin(call, &["open"]));

            self.withs
                .push((node.range(), node.items.iter().all(is_file)));
        }

        let is_class = stmt.is_class_def_stmt();
        self.classes += usize::from(is_class);
        visitor::walk_stmt(self, stmt);
        self.classes -= usize::from(is_class);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Call(call) => {
                let has_value = call
                    .arguments
                    .args
                    .first()
                    .is_some_and(|value| !value.is_starred_expr());

                // `vars(item)` and `super(Child, self)` say what they look at.
                if has_value && self.is_builtin(call, &["vars", "super"]) {
                    return self.visit_arguments(&call.arguments);
                }

                self.is_inspected |= call.arguments.is_empty() && self.is_builtin(call, &["dir"]);

                if counts_callers(call) {
                    self.pinned.push(call.range());
                }
            }
            Expr::Name(name) if self.borrowed.contains(name.id.as_str()) => {
                self.pinned.push(name.range());
            }
            Expr::Name(name) if !self.own.contains(name.id.as_str()) => match name.id.as_str() {
                "locals" | "vars" | "eval" | "exec" => self.is_inspected = true,
                "super" | "__class__" if self.classes == 0 => self.pinned.push(name.range()),
                _ => {}
            },
            Expr::Attribute(attribute) => {
                self.reads_locals |= attribute.attr.as_str() == "f_locals";
            }
            _ => {}
        }

        visitor::walk_expr(self, expr);
    }
}
