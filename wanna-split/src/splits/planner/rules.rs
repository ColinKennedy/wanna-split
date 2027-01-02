//! Classify the final helper interface, after any special handling of returns,
//! mutations or several sites that must move together.
use super::{ignores::Ignores, Code, Operation, StmtFunctionDef};

impl Operation {
    fn rule(&self) -> Code {
        if self.reuse.is_some() {
            Code::Reuse
        } else if self.yield_from {
            Code::YieldFrom
        } else if self.success_flag.is_some() {
            Code::ReturnsEarlyWithSignal
        } else if let Some(early) = &self.early_result {
            if early.flag.is_some() {
                Code::ReturnsEarlyWithSignal
            } else {
                Code::ReturnsEarly
            }
        } else if self.checks {
            Code::OnlyChecks
        } else if self.returns_or_none
            || self.returns_branch
            || self.returns.is_some()
            || self.converts.is_some()
            || self.fills.is_some()
        {
            Code::ReturnsAlways
        } else if self.owned_closure.is_some()
            || self.callback.is_some()
            || !self.local_functions.is_empty()
        {
            Code::Closure
        } else if !self.mutates.is_empty() || !self.changed.is_empty() || self.appends_to.is_some()
        {
            Code::Mutation
        } else if self.outputs.len() > 1 {
            Code::MultipleOutputs
        } else if self.outputs.is_empty() && self.assignment.is_none() {
            Code::Effect
        } else {
            self.code
        }
    }
}

pub(super) fn filter(
    plan: &mut Vec<Operation>,
    node: &StmtFunctionDef,
    ignores: &Ignores,
    enabled: &impl Fn(Code) -> bool,
) {
    let mut suppressed_groups = Vec::new();
    plan.retain_mut(|op| {
        op.code = op.rule();
        if !enabled(op.code)
            || ignores.suppresses(node, op.start, op.end, |selector| op.code.matches(selector))
        {
            if let Some(group) = op.reuse {
                suppressed_groups.push(group);
            }
            return false;
        }
        // A child only makes sense inside the suggested parent helper.
        if !op.children.is_empty() {
            filter(&mut op.children, node, ignores, enabled);
        }
        true
    });
    // Shared helpers are a single recommendation, even across several sites.
    if !suppressed_groups.is_empty() {
        plan.retain(|op| op.reuse.is_none_or(|id| !suppressed_groups.contains(&id)));
    }
}
