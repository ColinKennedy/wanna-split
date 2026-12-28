//! A named stage can hide an eager intermediate list that has no binding.
use read_that_back::splits::planner::analyze;

const ENTRIES: &str = "def schedule(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)
";

#[test]
fn collect_the_selected_keys_after_projecting_and_aggregating_all_rows() {
    for source in [
        ENTRIES.to_owned(),
        ENTRIES
            .replace("sorted(", "tuple(")
            .replace("job.cost", "job[1]"),
    ] {
        let found = analyze(&source, 1).unwrap();
        let op = &found[0].plans[0][0];
        assert_eq!((op.start, op.end), (2, 3));
        assert_eq!(op.inputs, ["batch"]);
        assert_eq!(op.hidden, ["totals"]);
        assert_eq!(op.outputs, ["queues"]);
        assert!(op.mutates.is_empty());
    }
}

#[test]
fn two_calls_need_a_private_aggregate_and_distinct_selection_and_result_fields() {
    for source in [
        ENTRIES.replace("job.cost", "job"),
        ENTRIES.replace("job.cost", "DEFAULT"),
        ENTRIES.replace("job.cost", "job.pop()"),
        ENTRIES.replace("job.cost", "(last := job.cost)"),
        ENTRIES.replace("batch.jobs or []", "catalog"),
        ENTRIES.replace("totals.entries()", "worker.entries()"),
        ENTRIES.replace(" if load >= 8", ""),
        ENTRIES.replace("load >= 8", "queue.active"),
        ENTRIES.replace("load >= 8", "load >= batch.minimum"),
        ENTRIES.replace("load >= 8", "load.pop()"),
        ENTRIES.replace("queue for", "load for"),
        ENTRIES.replace("sorted(", "defer("),
        ENTRIES.replace("batch, worker", "batch, worker, sorted"),
        format!(
            "from tools import defer as tuple\n{}",
            ENTRIES.replace("sorted(", "tuple(")
        ),
        ENTRIES.replace("worker.start(queues)", "worker.start(queues, totals)"),
        ENTRIES.replace(
            "    if not queues:\n        return []\n    return worker.start(queues)",
            "    return queues",
        ),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

const PAIRS: &str = "def compile_form(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(entry)) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)
";

#[test]
fn finish_all_lookups_before_constructing_records() {
    let found = analyze(PAIRS, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 3));
    assert_eq!(op.inputs, ["schema"]);
    assert_eq!(op.outputs, ["fields"]);
    assert!(op.hidden.is_empty() && !op.returns_branch);
    for source in [
        PAIRS.replace("lookup(entry)", "lookup(policy)"),
        PAIRS
            .replace("entry, result", "entry, entry")
            .replace("result", "entry"),
        PAIRS.replace("lookup(entry)", "schema.pop(entry)"),
        PAIRS.replace("lookup(entry)", "(later := lookup(entry))"),
        PAIRS.replace(
            "[(entry, lookup(entry)) for entry in schema.options]",
            "schema.options",
        ),
        PAIRS.replace("result if result else entry.default", "entry.default"),
        PAIRS.replace(
            "    if policy.strict:\n        check(policy)\n    return Form(fields, policy)",
            "    return fields",
        ),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

const RESHAPE: &str = "def transpose(table):
    if not table.valid:
        raise ValueError()
    width = len(table.columns)
    return arrange([[cell for row in table.column(i) for cell in row]
                    for i in range(width)])
";

#[test]
fn an_eager_reshape_returns_the_complete_result_after_the_guards() {
    let found = analyze(RESHAPE, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (4, 6));
    assert_eq!(op.inputs, ["table"]);
    assert_eq!(op.hidden, ["width"]);
    assert!(op.returns_branch && op.outputs.is_empty());
    for source in [
        RESHAPE.replace("table.column(i)", "table.rows"),
        RESHAPE.replace("for cell in row", "for cell in DEFAULT"),
        RESHAPE.replace("range(width)", "table.index"),
        RESHAPE.replace("arrange([[cell", "arrange([[DEFAULT"),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}
