//! Complete scans can hide local decisions while leaving the caller's next step visible.
use wanna_split::splits::planner::{analyze, render, Style};

const MODES: &str = "def start(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
        basic = True
        for feature in ['zoom', 'pan']:
            if not supports(camera, feature):
                basic = False
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)
";

#[test]
fn keep_both_complete_feature_scans_together_before_the_ordered_choice() {
    for source in [
        MODES.to_owned(),
        MODES.replace("['zoom', 'pan']", "('zoom', 'pan')"),
        MODES
            .replace("True", "initial")
            .replace("False", "True")
            .replace("initial", "False")
            .replace("not supports", "supports"),
    ] {
        let found = analyze(&source, 10).unwrap();
        let [plan] = found[0].plans.as_slice() else {
            panic!("{found:?}")
        };
        let [op] = plan.as_slice() else {
            panic!("{plan:?}")
        };
        assert_eq!((op.start, op.end), (5, 12));
        assert_eq!(op.inputs, ["camera"]);
        assert_eq!(op.outputs, ["wide", "basic"]);
        assert_eq!(op.hidden, ["feature"]);
        assert!(!op.checks && op.mutates.is_empty() && op.children.is_empty());
        assert!(op.complete_scans);
        assert!(
            render(&found, Style::Review).contains("Evaluate every test, including repeated ones")
        );
    }
}

const TOTAL: &str = "def inspect(self, data, count):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum(a.price * b.price for a, b in zip(values, values[1:] + values[:1]))
    self.cost = total / 4
    self.average = sum(v.price * v.amount for v in data) / count
    update(self)
";

#[test]
fn finish_the_reduction_in_the_helper_and_publish_its_value_in_the_caller() {
    let found = analyze(TOTAL, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 7));
    assert_eq!(op.inputs, ["count", "data", "self"]);
    assert!(op.outputs.is_empty() && op.mutates.is_empty());
    let assignment = op.assignment.as_ref().unwrap();
    assert_eq!(assignment.target, "self.cost");
    assert_eq!(assignment.value, "total / 4");
    assert!(op.hidden.contains(&"total".into()));
    assert!(render(&found, Style::Review).contains("return total / 4"));
    let wrapped = TOTAL.replace("total / 4", "(total\n        / 4)");
    let found = analyze(&wrapped, 1).unwrap();
    let assignment = found[0].plans[0][0].assignment.as_ref().unwrap();
    let function = format!("def calculate():\n    return {}\n", assignment.value);
    assert!(
        ruff_python_parser::parse_module(&function).is_ok(),
        "{function}"
    );
}
