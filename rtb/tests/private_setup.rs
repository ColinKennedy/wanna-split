//! The caller can forget how a local collection or prepared call was built.
use read_that_back::splits::planner::analyze;

const RENDER: &str = "def render(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    setup.install(painter)
    output = painter.render(options)
    publish(output)
";

#[test]
fn keep_private_setup_and_observation_with_the_receiver() {
    let found = analyze(RENDER, 1).unwrap();
    let [step] = found[0].plans[0].as_slice() else {
        panic!("{found:?}")
    };
    assert_eq!((step.start, step.end), (3, 7));
    assert_eq!(step.inputs, ["job"]);
    assert_eq!(step.outputs, ["output"]);
    assert_eq!(step.hidden, ["options", "painter"]);
}

#[test]
fn setup_must_reach_the_result_without_reading_an_unrelated_local() {
    for changed in [
        RENDER.replace("setup.install(painter)", "job.install(painter)"),
        RENDER.replace("setup.install(painter)", "setup.install(options)"),
        RENDER.replace("trace('options', options)", "trace(job, options)"),
        RENDER.replace("painter.render(options)", "painter.render()"),
        RENDER.replace("setup.install(painter)", "flush()"),
        RENDER.replace("publish(output)", "publish(output, painter)"),
    ] {
        for found in analyze(&changed, 3).unwrap() {
            for op in found.plans.iter().flatten() {
                assert_ne!((op.start, op.end), (3, 7), "{changed}\n{op:?}");
            }
        }
    }
}

const SELECT: &str = "def classify(rows, options, more):
    removed = set()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(row.name)
    expire(removed)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)
";

#[test]
fn repeated_loop_targets_are_private_bindings_but_not_hidden_names() {
    let found = analyze(SELECT, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 10));
    assert_eq!(op.inputs, ["options", "rows"]);
    assert_eq!(op.outputs, ["removed"]);
    assert_eq!(op.hidden, ["found"]);
}

#[test]
fn unrelated_writes_and_custom_collections_do_not_earn_the_traversal_bonus() {
    for changed in [
        SELECT.replace("= set()", "= state"),
        SELECT.replace("= set()", "= custom()"),
        SELECT.replace("removed.add(row.name)", "removed.add(options)"),
        SELECT.replace("removed.add(row.name)", "removed.add(row.pop())"),
        SELECT.replace(
            "removed.add(row.name)",
            "removed.add(row.name)\n            publish(row)",
        ),
        SELECT.replace(
            "removed.add(row.name)",
            "removed.add(row.name)\n            row.active = False",
        ),
        SELECT.replace("expire(removed)", "expire(removed, found)"),
    ] {
        for found in analyze(&changed, 3).unwrap() {
            for op in found.plans.iter().flatten() {
                assert_ne!(op.outputs, ["removed"], "{changed}\n{op:?}");
            }
        }
    }
}
