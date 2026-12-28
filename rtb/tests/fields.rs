//! One unpacked value can supply a whole family of related field writes.
use read_that_back::splits::planner::{analyze, render, Style};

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

const CLOCK: &str = "def update(clock, encoded):
    check_timezone(clock)
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute
";

#[test]
fn the_source_and_object_can_be_different_inputs() {
    let found = analyze(CLOCK, 1).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}");
    };
    let op = &finding.plans[0][0];
    assert_eq!((op.start, op.end), (3, 6));
    assert_eq!(op.inputs, ["clock", "encoded"]);
    assert_eq!(op.hidden, ["hour", "minute"]);
}

fn no_field_group(source: &str) {
    for finding in analyze(source, 5).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(
                !op.outputs.is_empty() || op.returns.is_some(),
                "{op:?}\n{source}"
            );
        }
    }
}

#[test]
fn no_group_for_unrelated_or_partly_shared_writes() {
    for change in [
        WINDOW.replace("self.settings.green", "self.preview.green"),
        WINDOW.replace("self.settings.green", "self.settings.red"),
        WINDOW.replace("float(green)", "default_green()"),
        WINDOW.replace("float(green)", "float(green)\n        notify()"),
        WINDOW.replace("float(green)", "float(previous := green)"),
        WINDOW.replace("self.settings.", "self.settings()."),
        WINDOW.replace("self.settings.tint =", "self.settings.tint +="),
        format!("{WINDOW}        notify(red)\n"),
        CLOCK.replace("hour * 60 + minute", "hour + hour"),
        CLOCK.replace("hour * 60 + minute", "[hour for hour in minute]"),
        CLOCK.replace("hour, minute =", "hour, minute, second ="),
        CLOCK.replace("unpack(encoded)", "encoded"),
        CLOCK.replace("minute = minute", "minute = 0"),
        format!("{CLOCK}    return minute\n"),
    ] {
        no_field_group(&change);
    }
}

#[test]
fn a_guard_and_a_forwarding_return_are_too_little_for_the_caller() {
    let builder = CLOCK.replace("    check_timezone(clock)\n", "");
    for source in [
        builder.clone(),
        format!("{builder}    return clock\n"),
        CLOCK.replace(
            "check_timezone(clock)",
            "if not encoded:\n        raise ValueError()",
        ),
    ] {
        no_field_group(&source);
    }
}
