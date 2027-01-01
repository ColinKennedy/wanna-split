//! One unpacked value can supply a whole family of related field writes.
use wanna_split::splits::planner::{analyze, render, Style};

const WINDOW: &str = "class Builder:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.settings.green = float(green)
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint = blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()
";

#[test]
fn keep_all_dependent_writes_together_and_stop_before_the_next_field() {
    let found = analyze(WINDOW, 5).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}");
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}");
    };
    assert_eq!((op.start, op.end), (5, 13));
    assert_eq!(op.inputs, ["self"]);
    assert_eq!(op.hidden, ["blue", "green", "red"]);
    assert!(op.outputs.is_empty() && op.returns.is_none() && op.appends_to.is_none());
    assert!(render(&found, Style::Deep).contains("call for side effects in place"));
}
