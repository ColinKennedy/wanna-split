//! Weigh what speaks for and against suggesting a range that can move.
//!
//! No single fact settles whether a range is one operation. Each one here is
//! something that a reader can see, such as an input that nothing else needs.
//! `experiments/fit_evidence.py` works out how much each fact counts, from
//! the helpers that people wrote. After changing a fact, run it again.
use super::names::Evidence;
use super::weights::WEIGHTS;
use super::*;
use serde::Serialize;

/// The kinds of statements that say something about a range.
#[derive(Clone, Copy, PartialEq, Eq)]
enum Kind {
    Effect,
    Call,
    If,
    Loop,
    Try,
    With,
    Other,
}

/// What kind each statement is, by its place in the source.
#[derive(Default)]
pub(super) struct Kinds {
    kinds: HashMap<TextRange, Kind>,
    /// Whether something here runs later, runs elsewhere or cleans up. A shape
    /// that a range has in such a function says little by itself.
    pub is_layered: bool,
}

impl<'a> Visitor<'a> for Kinds {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        let kind = match stmt {
            Stmt::Expr(_) => Kind::Effect,
            Stmt::Assign(node) if node.value.is_call_expr() => Kind::Call,
            Stmt::If(_) => Kind::If,
            Stmt::For(_) | Stmt::While(_) => Kind::Loop,
            Stmt::Try(_) => Kind::Try,
            Stmt::With(_) => Kind::With,
            _ => Kind::Other,
        };
        self.is_layered |= matches!(
            stmt,
            Stmt::With(_) | Stmt::FunctionDef(_) | Stmt::ClassDef(_) | Stmt::Global(_)
        );
        self.kinds.insert(stmt.range(), kind);
        visitor::walk_stmt(self, stmt);
    }

    fn visit_expr(&mut self, expr: &'a Expr) {
        self.is_layered |= matches!(
            expr,
            Expr::Lambda(_)
                | Expr::Generator(_)
                | Expr::Yield(_)
                | Expr::YieldFrom(_)
                | Expr::Await(_)
        ) || matches!(expr, Expr::Name(name) if name.id.as_str() == "super");
        visitor::walk_expr(self, expr);
    }
}

/// Where a range is within its function.
pub(super) struct Place<'a> {
    pub kinds: &'a Kinds,
    pub block: &'a Block,
    /// How many blocks surround this one.
    pub depth: usize,
    /// How many lines the body of the function has.
    pub total_lines: usize,
}

/// What each fact is called, in the order of `Facts`.
pub const NAMES: [&str; 49] = [
    "constant",
    "hides a name",
    "hides two names",
    "private values with a reused name",
    "inputs",
    "one input",
    "no input",
    "inputs that are locals",
    "last use of a local input",
    "previous step works on the output",
    "outputs",
    "two outputs",
    "no output",
    "changes an input",
    "chooses the output in several places",
    "several steps write the output",
    "only the next step needs the output",
    "next step replaces the output",
    "next step returns the output",
    "next step is unrelated",
    "names shared with the previous step",
    "names shared with the next step",
    "finishes the function",
    "only checks",
    "steps that no value connects",
    "only calls",
    "starts with an effect",
    "starts with a check",
    "ends while changing a value",
    "one compound statement",
    "one if statement",
    "ends with a compound statement",
    "ends with a loop",
    "ends with a try",
    "ends with a with",
    "compound statements",
    "a whole block",
    "depth",
    "log of the lines",
    "share of the function",
    "share of the function, squared",
    "works on its own object",
    "two long steps in a row",
    "a whole block that chooses the output",
    "a whole block that finishes the function",
    "hides a name, by names shared with the previous step",
    "starts with a check, several steps write the output",
    "two outputs, by steps that no value connects",
    "starts with an effect, by names shared with the previous step",
];

/// The place of "finishes the function".
const FINISHES: usize = 22;
/// The place of "two long steps in a row", which takes the other ranges to know.
const LONG_STEPS: usize = 42;

pub type Facts = [f64; NAMES.len()];

/// A range along with everything needed to compare it to the others.
pub(super) struct Proposal {
    pub facts: Facts,
    /// Locals that live and die inside.
    pub private: Vec<String>,
    /// Whether the interface is small and nothing that belongs here is left out.
    pub is_complete: bool,
    /// Whether the next line only gives another name to the result.
    pub leaves_rename: bool,
}

/// Check for `result = found`, where nothing after it reads the local `found`.
fn ends_step(syntax: &Syntax, flow: &Dataflow, statement: &Statement, uses: &Uses) -> bool {
    let sources = uses.touched.without(&uses.written);
    syntax.renames.contains(&statement.range)
        && sources.iter().all(|id| {
            !flow.parameters.contains(id)
                && syntax
                    .mentions
                    .get(flow.names[id].as_str())
                    .into_iter()
                    .flatten()
                    .all(|at| at.start() < statement.range.end())
        })
}

fn flag(fact: bool) -> f64 {
    f64::from(u8::from(fact))
}

pub(in crate::splits::planner) fn number(count: usize) -> f64 {
    f64::from(u32::try_from(count).unwrap_or(u32::MAX))
}

fn size(names: &NameSet) -> usize {
    names.iter().count()
}

impl Proposal {
    /// Look at a range from the outside, as its caller would.
    pub fn new(
        syntax: &Syntax,
        subject: &Subject,
        place: &Place,
        movable: &Movable,
    ) -> Option<Self> {
        let flow = subject.flow;
        let Movable {
            split,
            statements: run,
            uses,
            ..
        } = movable;
        let block = &place.block.statements;
        let range = split.range;
        let lines = movable.end - movable.start + 1;
        let first = block.iter().position(|st| range.contains_range(st.range))?;
        let evidence = Evidence::new(syntax, subject, place.block, split)?;
        let previous = first.checked_sub(1).map(|at| Uses::new(flow, &block[at]));
        let following = block.get(first + run.len());
        let next = following.map(|st| Uses::new(flow, st));

        let named = |list: &[String]| -> NameSet {
            (0..flow.names.len())
                .filter(|&id| list.contains(&flow.names[id]))
                .collect()
        };
        let (inputs, outputs) = (named(&split.inputs), named(&split.outputs));
        let mut made = NameSet::default();
        let mut touched = NameSet::default();
        for one in uses {
            made.extend(&one.written);
            made.extend(&one.changed);
            touched.extend(&one.touched);
        }
        let local = |names: &NameSet| names.without(&flow.parameters);
        let later = |id: usize| {
            syntax
                .mentions
                .get(flow.names[id].as_str())
                .into_iter()
                .flatten()
                .filter(|at| at.start() >= range.end())
        };
        let local_inputs = local(&inputs);
        let spent = |id: &usize| later(*id).next().is_none();
        // A step belongs to the range if it only prepares a value for it.
        // A loop or branch is a step of its own. So is the end of one, where a
        // result gets its final name.
        let is_prepared = previous.as_ref().is_some_and(|one| {
            let before = &block[first - 1];
            !before.is_compound
                && !ends_step(syntax, flow, before, one)
                && one.written.and(&inputs).iter().any(|id| spent(&id))
        });
        let is_handed_over = following.is_some_and(|next| {
            !split.outputs.is_empty()
                && outputs
                    .iter()
                    .all(|id| later(id).all(|at| next.range.contains_range(*at)))
        });
        // Other code can use a private name again without sharing its value.
        let reused = named(&evidence.reused);
        let shared = |other: Option<&Uses>| {
            other.map_or(0, |other| {
                size(&local(&other.touched.and(&touched)).without(&reused))
            })
        };
        let writes_output = |one: &Uses| !one.written.and(&outputs).is_empty();
        let kind = |st: &Statement| {
            place
                .kinds
                .kinds
                .get(&st.range)
                .copied()
                .unwrap_or(Kind::Other)
        };
        let last = run[run.len() - 1];
        let compounds = run.iter().filter(|st| st.is_compound).count();
        let is_single = run.len() == 1;
        let finishes = movable.finishes;
        let private = [&evidence.forgotten[..], &evidence.reused[..]].concat();
        // A method gets its own object for free.
        let is_method = split
            .inputs
            .iter()
            .any(|name| name == "self" || name == "cls");
        let share = number(lines) / number(place.total_lines.max(lines));

        let hides_name = flag(!evidence.forgotten.is_empty());
        let two_outputs = flag(split.outputs.len() == 2);
        let chooses_output = flag(evidence.chooses_output);
        let several_writes = flag(uses.iter().filter(|one| writes_output(one)).count() > 1);
        let shared_before = number(shared(previous.as_ref()));
        let loose_seams = number(evidence.loose_seams);
        let starts_with_effect = flag(kind(run[0]) == Kind::Effect);
        let starts_with_check = flag(kind(run[0]) == Kind::If && uses[0].written.is_empty());
        let whole_block = flag(place.depth > 0 && run.len() == block.len());
        let facts = [
            1.0,
            hides_name,
            flag(evidence.forgotten.len() > 1),
            number(evidence.reused.len().min(4)),
            number(split.inputs.len()),
            flag(split.inputs.len() == 1),
            flag(split.inputs.is_empty()),
            number(size(&local_inputs)),
            number(local_inputs.iter().filter(spent).count()),
            flag(evidence.resumes_output),
            number(split.outputs.len()),
            two_outputs,
            flag(split.outputs.is_empty() && !finishes),
            flag(!split.updated.is_empty()),
            chooses_output,
            several_writes,
            flag(is_handed_over),
            flag(next.as_ref().is_some_and(writes_output)),
            flag(
                is_handed_over && following.is_some_and(|st| syntax.forwarding.contains(&st.range)),
            ),
            flag(
                next.as_ref()
                    .is_some_and(|one| one.touched.and(&made).is_empty()),
            ),
            shared_before,
            number(shared(next.as_ref())),
            flag(finishes),
            flag(split.code == Code::OnlyChecks),
            loose_seams,
            flag(
                !is_single
                    && run
                        .iter()
                        .all(|st| matches!(kind(st), Kind::Call | Kind::Effect)),
            ),
            starts_with_effect,
            starts_with_check,
            flag(!last.is_compound && !uses[uses.len() - 1].changed.is_empty()),
            flag(is_single && compounds == 1),
            flag(is_single && kind(last) == Kind::If),
            flag(last.is_compound),
            flag(kind(last) == Kind::Loop),
            flag(kind(last) == Kind::Try),
            flag(kind(last) == Kind::With),
            number(compounds.min(3)),
            whole_block,
            number(place.depth),
            number(lines).ln(),
            share,
            share * share,
            flag(is_method),
            // `score` fills this in, at `LONG_STEPS`.
            0.0,
            // Some facts mean more, or less, beside another one.
            whole_block * chooses_output,
            whole_block * flag(finishes),
            hides_name * shared_before,
            starts_with_check * several_writes,
            two_outputs * loose_seams,
            starts_with_effect * shared_before,
        ];
        // Without its last line, the helper would name a result that the caller
        // immediately renames.
        let leaves_rename =
            is_handed_over && following.is_some_and(|st| syntax.renames.contains(&st.range));
        // A plain assignment at the end is no use if nothing reads it.
        let has_outcome =
            !split.outputs.is_empty() || finishes || last.is_compound || kind(last) == Kind::Effect;
        // A few named calls that feed another call already read as a workflow.
        let is_workflow = run.iter().all(|st| syntax.calls.contains(&st.range));
        // One name can hold a whole operation together, if it is long enough.
        // A `try` that is a whole branch is what that branch does. Its decision
        // and its handling belong together in the caller.
        let is_lone_try = whole_block > 0.0 && is_single && kind(last) == Kind::Try;
        let hides_enough = private.len() >= 2 || (private.len() == 1 && lines >= 5 && !is_lone_try);
        // Plain statements that only have effects, such as setting fields, are
        // easy to read where they are.
        let is_flat_effect =
            split.outputs.is_empty() && !finishes && run.iter().all(|st| !st.is_compound);
        let is_complete = (last.is_compound || !is_single)
            && split.inputs.len() <= 3
            && evidence.loose_seams <= 1
            && hides_enough
            && has_outcome
            && !is_workflow
            && !is_prepared
            && !is_flat_effect
            && !leaves_rename;
        Some(Self {
            facts,
            private,
            is_complete,
            leaves_rename,
        })
    }
}

/// How a range divides into two complete neighbors.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Seam {
    /// It does not, or only into something small.
    Unclear,
    /// The first of two long steps hands a single value to the second.
    OneValue,
    /// The second needs nothing from the first. These are two operations,
    /// even though a single helper could hold both.
    Nothing,
}

/// Fewer lines than this can be a detail of the step beside them.
const LONG_STEP: usize = 4;

fn find_seam(whole: &Candidate, pool: &[Candidate]) -> Seam {
    let lines = |c: &Candidate| c.op.end - c.op.start + 1;
    let is_part = |c: &&Candidate| c.is_complete && c.size < whole.size;
    let starts = pool.iter().filter(is_part);
    starts
        .filter(|c| c.range.start() == whole.range.start())
        .flat_map(|first| {
            pool.iter()
                .filter(is_part)
                .filter(|second| {
                    second.range.end() == whole.range.end()
                        && second.range.start() >= first.range.end()
                        && first.size + second.size == whole.size
                })
                .map(move |second| {
                    let mut outputs = first.op.outputs.iter();
                    if !outputs.any(|name| second.op.inputs.contains(name)) {
                        Seam::Nothing
                    } else if first.op.outputs.len() == 1
                        && lines(first).min(lines(second)) >= LONG_STEP
                    {
                        Seam::OneValue
                    } else {
                        Seam::Unclear
                    }
                })
        })
        .max()
        .unwrap_or(Seam::Unclear)
}

/// Drop the ranges that hold two operations, and score the others.
pub(super) fn score(pool: &mut Vec<Candidate>, is_layered: bool) {
    let seams: Vec<_> = pool.iter().map(|c| find_seam(c, pool)).collect();
    for (c, seam) in pool.iter_mut().zip(&seams) {
        c.facts[LONG_STEPS] = flag(*seam == Seam::OneValue);
    }
    let mut seams = seams.into_iter();
    pool.retain(|_| seams.next() != Some(Seam::Nothing));
    for c in pool.iter_mut() {
        let evidence: f64 = c.facts.iter().zip(WEIGHTS).map(|(a, b)| a * b).sum();
        let shape = number(c.shape_value);
        // An incomplete range counts for nothing but its shape.
        c.value = if c.is_complete {
            evidence + bonus(c)
        } else {
            0.0
        };
        if !is_layered {
            c.value = c.value.max(SHAPE_LEAST * shape);
        }
        if c.leaves_rename {
            c.value = c.value.min(LAST_RESORT);
        }
    }
    repeats::share_value(pool);
}

/// What the last step of a function earns if the step before it moves as well.
///
/// Ending the function counts against a range, because the caller would lose
/// its result. That matters less in a caller that only names its steps.
pub(in crate::splits::planner) fn last_step_credit() -> f64 {
    (LAST_STEP_SHARE * -WEIGHTS[FINISHES]).max(0.0)
}

/// How much of what ending the function costs a last step gets back.
const LAST_STEP_SHARE: f64 = 0.65;
/// A shorter ending reads well where it is.
pub(super) const LAST_STEP: usize = 6;

/// What the evidence leaves out.
fn bonus(c: &Candidate) -> f64 {
    let saved = c.copies.map_or(0, |_| c.op.end - c.op.start + 1);
    SHAPE_BONUS * number(c.shape_value) + COPY_BONUS * number(saved)
}

/// What each line that has a copy adds. Copies are too rare to learn this from
/// people. Ten lines make up for about one input and one output.
const COPY_BONUS: f64 = 0.2;
/// What a point of a known shape adds to the evidence.
const SHAPE_BONUS: f64 = 0.05;
/// What a point is worth when the evidence says less.
pub(in crate::splits::planner) const SHAPE_LEAST: f64 = 0.1;
/// Enough to be an inner step, but too little to compete with another range.
const LAST_RESORT: f64 = 0.01;

/// The ranges of one function that compete on evidence, to fit weights to.
#[derive(Default, Serialize)]
pub struct Survey {
    /// How many lines the body of the function has.
    pub lines: usize,
    pub ranges: Vec<Row>,
}

#[derive(Serialize)]
pub struct Row {
    pub start: usize,
    pub end: usize,
    /// What its shape adds to the evidence.
    pub bonus: f64,
    #[serde(serialize_with = "serialize_facts")]
    pub facts: Facts,
}

// serde has no arrays of this length.
fn serialize_facts<S: serde::Serializer>(facts: &Facts, serializer: S) -> Result<S::Ok, S::Error> {
    facts.as_slice().serialize(serializer)
}

/// List the facts about each complete range of the first function.
pub fn survey(source: &str) -> Result<Survey, ruff_python_parser::ParseError> {
    let parsed = parse_module(source)?;
    let newlines: Vec<_> = source.match_indices('\n').map(|(i, _)| i).collect();
    let functions = find_functions(&parsed.syntax().body);
    let Some(function) = functions.first() else {
        return Ok(Survey::default());
    };
    let flow = dataflow::trace(function.node);
    let ranges = list_candidates(
        source,
        parsed.tokens(),
        &newlines,
        function.node,
        &flow,
        &HashSet::new(),
    );
    Ok(Survey {
        lines: count_lines(source, &flow),
        ranges: ranges
            .into_iter()
            .filter(|c| c.is_complete)
            .map(|c| Row {
                start: c.op.start,
                end: c.op.end,
                bonus: bonus(&c),
                facts: c.facts,
            })
            .collect(),
    })
}
