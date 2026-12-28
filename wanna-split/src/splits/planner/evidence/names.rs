//! Measure what a range's own code says about being one operation.
use super::*;

/// Facts about a range for ranking it. None of them makes a range safe to move.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Evidence {
    /// Locals that the caller no longer mentions.
    pub forgotten: Vec<String>,
    /// Locals whose values stay inside, although the caller uses the same name
    /// for something else.
    pub reused: Vec<String>,
    /// The last statement chooses the result, by giving it a value in several places.
    pub chooses_output: bool,
    /// Inputs that the caller computes first, rather than its own parameters.
    pub local_inputs: usize,
    /// Places between two statements that no value from inside the range crosses.
    pub loose_seams: usize,
    /// The statement before the range already works on one of its outputs.
    pub resumes_output: bool,
}

impl Evidence {
    pub(super) fn new(
        syntax: &Syntax,
        subject: &Subject,
        block: &Block,
        split: &Split,
    ) -> Option<Self> {
        let flow = subject.flow;
        let inside = |st: &Statement| split.range.contains_range(st.range);
        let first = block.statements.iter().position(inside)?;
        let statements: Vec<_> = block.statements[first..]
            .iter()
            .take_while(|st| inside(st))
            .collect();
        let uses: Vec<_> = statements.iter().map(|st| Uses::new(flow, st)).collect();
        let is_parameter = |name: &String| flow.parameters.iter().any(|id| flow.names[id] == *name);
        let (forgotten, reused) = split
            .moved
            .iter()
            .filter(|name| !expires_elsewhere(syntax, flow, &statements, split, name))
            .cloned()
            .partition(|name| syntax.confined(name, split.range) && !is_parameter(name));

        Some(Self {
            forgotten,
            reused,
            chooses_output: syntax.chooses_output(statements.last()?, split),
            local_inputs: split.inputs.iter().filter(|n| !is_parameter(n)).count(),
            loose_seams: count_loose_seams(subject, &statements, &uses),
            resumes_output: first > 0 && works_on_output(flow, &block.statements[first - 1], split),
        })
    }
}

fn works_on_output(flow: &Dataflow, statement: &Statement, split: &Split) -> bool {
    let uses = Uses::new(flow, statement);
    split.outputs.iter().any(|name| {
        flow.names
            .iter()
            .position(|other| other == name)
            .is_some_and(|id| uses.written.contains(id) || uses.changed.contains(id))
    })
}

/// The end of `except ... as name` also removes a value that `name` had before.
/// A helper would leave the caller's value alone, so that name is not private.
fn expires_elsewhere(
    syntax: &Syntax,
    flow: &Dataflow,
    statements: &[&Statement],
    split: &Split,
    name: &str,
) -> bool {
    !syntax.confined(name, split.range)
        && statements.iter().any(|st| {
            flow.steps[st.steps[0].clone()]
                .iter()
                .any(|step| matches!(step.event, Event::Expire(id) if flow.names[id] == name))
        })
}

impl Syntax<'_> {
    /// Several branches that each store the only result answer one question.
    /// An output that is also an input is adjusted, not chosen.
    pub(super) fn chooses_output(&self, last: &Statement, split: &Split) -> bool {
        last.is_compound
            && split
                .outputs
                .iter()
                .all(|name| !split.inputs.contains(name))
            && self
                .stores
                .iter()
                .filter(|(name, at)| {
                    last.range.contains_range(*at) && split.outputs.iter().any(|n| n == name)
                })
                .count()
                >= 2
    }
}

/// Two halves that share no value of their own are often two operations. A
/// value connects them only if it is still needed at the point between them.
fn count_loose_seams(subject: &Subject, statements: &[&Statement], uses: &[Uses]) -> usize {
    let mut written = NameSet::default();

    (1..statements.len())
        .filter(|&at| {
            written.extend(&uses[at - 1].written);
            let mut needed = NameSet::default();
            for steps in &statements[at].steps {
                needed.extend(&subject.needed[steps.start]);
            }
            let carried = written.and(&needed);
            uses[at..]
                .iter()
                .all(|later| later.touched.and(&carried).is_empty())
        })
        .count()
}

/// A range that can move without changing what the function does.
#[derive(Clone, Debug)]
pub struct Range {
    pub function: String,
    pub start: usize,
    pub end: usize,
    pub inputs: Vec<String>,
    pub outputs: Vec<String>,
    /// How the caller returns, if every path through the range leaves it.
    pub finishes: bool,
    pub evidence: Evidence,
}

/// List the evidence for every range that the planner could suggest, whatever
/// its value. Use it to compare boundaries, not to show them to an editor.
pub fn survey(source: &str) -> Result<Vec<Range>, ruff_python_parser::ParseError> {
    let parsed = parse_module(source)?;
    let newlines: Vec<_> = source.match_indices('\n').map(|(i, _)| i).collect();
    let mut ranges = vec![];
    let mut scopes = Scopes::default();
    for function in find_functions(&parsed.syntax().body) {
        let mut syntax = Syntax::default();
        syntax.visit_body(&function.node.body);
        syntax.results.visit_body(&function.node.body);
        let flow = dataflow::trace(function.node);
        let enclosing = scopes.enter(function.node, &flow);
        let mut subject = Subject::new(source, &flow, &[]);
        subject.planning = true;
        let Some(safety) = Safety::new(function.node, &subject, &enclosing) else {
            continue;
        };
        for block in flow.blocks.iter().filter(|b| b.statements.len() <= 120) {
            for split in subject.find_candidates(block) {
                let Some(movable) =
                    Movable::new(&syntax, &safety, &subject, block, &split, &newlines)
                else {
                    continue;
                };
                if let Some(evidence) = Evidence::new(&syntax, &subject, block, &split) {
                    ranges.push(Range {
                        function: function.name.clone(),
                        start: movable.start,
                        end: movable.end,
                        finishes: movable.finishes,
                        inputs: split.inputs.clone(),
                        outputs: split.outputs.clone(),
                        evidence,
                    });
                }
            }
        }
    }
    Ok(ranges)
}
