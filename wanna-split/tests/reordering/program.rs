//! Apply a plan to Python code, then run the code before and after.
use serde_json::{json, Value};
use std::io::Write;
use std::process::{Command, Stdio};
use wanna_split::splits::planner::{Operation, Side};

/// Runs each program of the JSON on stdin and prints what it saw as JSON.
const RUNNER: &str = r#"
import ast
import json
import sys


def run(source, calls):
    seen = []
    names = {"log": lambda *values: seen.append(repr(values))}
    code = "\n".join(("from __future__ import annotations", calls, source))
    exec(compile(code, "program", "exec"), names)
    for call in names["CALLS"]:
        try:
            seen.append("returned " + repr(call()))
        except Exception as error:
            seen.append("raised " + repr(error))
    return seen


def find_names(source, function):
    """Get the parameters and local variables that the function mentions."""
    nodes = list(ast.walk(ast.parse(source)))
    node = next(
        node for node in nodes if isinstance(node, ast.FunctionDef) and node.name == function
    )
    nodes = list(ast.walk(node))
    inner = {
        id(name)
        for part in nodes
        if isinstance(part, ast.comprehension)
        for name in ast.walk(part.target)
    }
    names = {part.arg for part in nodes if isinstance(part, ast.arg)}
    names |= {
        part.id
        for part in nodes
        if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Store) and id(part) not in inner
    }
    names |= {part.name for part in nodes if isinstance(part, ast.ExceptHandler) and part.name}
    return sorted(names)


task = json.load(sys.stdin)
json.dump(
    [
        {"seen": run(source, task["calls"]), "names": find_names(source, task["function"])}
        for source in task["sources"]
    ],
    sys.stdout,
)
"#;

/// What one version of a function did, and what it still mentions.
#[derive(Debug)]
pub struct Outcome {
    pub seen: Vec<String>,
    pub names: Vec<String>,
}

/// Run every version of `function` with the same calls.
pub fn run(function: &str, calls: &str, sources: &[&str]) -> Vec<Outcome> {
    let mut python = Command::new("python")
        .args(["-I", "-c", RUNNER])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .expect("these tests need `python`");
    let task = json!({"function": function, "calls": calls, "sources": sources});
    let mut input = python.stdin.take().unwrap();
    input.write_all(task.to_string().as_bytes()).unwrap();
    drop(input);
    let output = python.wait_with_output().unwrap();
    assert!(output.status.success());
    let strings = |value: &Value| {
        let values = value.as_array().unwrap().iter();
        values
            .map(|text| text.as_str().unwrap().to_owned())
            .collect()
    };
    serde_json::from_slice::<Value>(&output.stdout)
        .unwrap()
        .as_array()
        .unwrap()
        .iter()
        .map(|outcome| Outcome {
            seen: strings(&outcome["seen"]),
            names: strings(&outcome["names"]),
        })
        .collect()
}

/// Do what the suggestions say about moving a line, and nothing else.
pub fn reorder(source: &str, plan: &[Operation]) -> String {
    let mut lines: Vec<_> = source.split('\n').map(str::to_owned).collect();
    for op in plan {
        move_line(&mut lines, op);
    }
    lines.join("\n")
}

/// Write a helper for every suggestion of a plan.
pub fn split(source: &str, plan: &[Operation]) -> String {
    let mut lines: Vec<_> = source.split('\n').map(str::to_owned).collect();
    let mut helpers = Vec::new();
    for (index, op) in plan.iter().enumerate().rev() {
        check_kind(op);
        let (start, end) = move_line(&mut lines, op);
        let first = &lines[start - 1];
        let indent = first[..first.len() - first.trim_start().len()].to_owned();
        let outputs = op.outputs.join(", ");
        let call = format!("_helper_{index}({})", op.inputs.join(", "));
        let call = if outputs.is_empty() {
            format!("{indent}{call}")
        } else {
            format!("{indent}{outputs} = {call}")
        };
        helpers.push(format!("\ndef _helper_{index}({}):", op.inputs.join(", ")));
        for line in lines.splice(start - 1..end, [call]) {
            let line = line.strip_prefix(&indent).unwrap_or(line.trim_start());
            helpers.push(format!("    {line}"));
        }
        helpers.push(format!("    return {outputs}"));
    }
    lines.extend(helpers);
    lines.join("\n")
}

/// Move the one line out of the block. Returns the lines of the block after that.
fn move_line(lines: &mut Vec<String>, op: &Operation) -> (usize, usize) {
    let Some(reorder) = &op.reorder else {
        return (op.start, op.end);
    };
    let moved: Vec<_> = lines
        .drain(reorder.lines.start - 1..reorder.lines.end)
        .collect();
    let count = moved.len();
    match reorder.to {
        Side::Before => {
            lines.splice(op.start - 1..op.start - 1, moved);
            (op.start + count, op.end)
        }
        Side::After => {
            lines.splice(op.end - count..op.end - count, moved);
            (op.start, op.end - count)
        }
    }
}

/// Turn down every suggestion that is more than a call with plain results.
fn check_kind(op: &Operation) {
    const KNOWN: &[&str] = &[
        "code",
        "start",
        "end",
        "inputs",
        "outputs",
        "mutates",
        "changed",
        "hidden",
        "forwarded",
        "checks",
        "reorder",
        "children",
    ];
    let report = serde_json::to_value(op).unwrap();
    for key in report.as_object().unwrap().keys() {
        assert!(KNOWN.contains(&key.as_str()), "cannot apply `{key}`");
    }
}
