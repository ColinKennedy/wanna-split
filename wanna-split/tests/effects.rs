//! Check updates to values from outside a range, and helpers that give nothing back.
mod common;

use common::analyze_longer;
use wanna_split::splits::planner::{render, Style};

const TOUCH: &str = "def remove(self, name):
    if self.locked:
        raise Locked(name)
    self.repository.remove(name)
    path = join(self.location, name)
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, None)
        self.clear()
    return True
";

#[test]
fn an_effect_is_described_without_a_result() {
    let findings = analyze_longer(TOUCH, 1);
    let note = "This may change self in place. The caller sees that without a result.";
    for style in [Style::Caller, Style::Review, Style::Deep] {
        let text = render(&findings, style);
        assert!(text.contains("Lines 5-9: (name, self) -> call for side effects in place"));
        assert!(text.contains(note), "{text}");
        assert!(!text.contains("assign the result back"), "{text}");
    }
    assert!(!render(&findings, Style::Ranges).contains(note));

    // Nothing that the caller passed in changes, so say nothing about it.
    let quiet = TOUCH.replace("        self.clear()\n", "");
    let findings = analyze_longer(&quiet, 1);
    assert!(findings[0].plans[0][0].changed.is_empty());
    assert!(!render(&findings, Style::Review).contains("may change"));
    let report = serde_json::to_value(&findings).unwrap();
    assert!(report[0]["plans"][0][0].get("changed").is_none());
}
