//! A caller can own a report without owning every formatting decision.
use wanna_split::splits::planner::{analyze, render, Style};

const REPORT: &str = "class Inspector:
    def describe(self, window):
        rows = self.measure(window)
        if window.native:
            lines = ['native']
        else:
            lines = ['embedded']
        lines.append(f'{len(rows)} rows')
        for index, row in enumerate(rows):
            top = min(y for _, y in row)
            bottom = max(y for _, y in row)
            lines.append(f'{index}: {top}..{bottom}')

        columns = self.columns(rows)
        if columns:
            lines.append('Columns')
            for x, members in columns:
                text = ', '.join(name for name in members if name)
                lines.append(f'{x}: {text}')

        order: list
        refs: list = []
        if window.native:
            order = self.tabs(window)
        else:
            order = self.items(window)
        if order:
            lines.append('Tabs')
            named = []
            for item in order:
                key = register(item)
                if key is not None:
                    named.append((key, item.name))
            refs = [ref for ref, _ in named]
            for n, (ref, label) in enumerate(named, 1):
                lines.append(f'{n}: {ref} {label}')

        pairs = []
        for child in window.children:
            buddy = child.buddy()
            if buddy:
                pairs.append((child, buddy))
        if pairs:
            lines.append('Labels')
            for widget, target in pairs:
                identity = register(widget)
                lines.append(f'{identity}: {register(target)}')
        if window.truncated:
            lines.append('Truncated')
        return {'text': '\\n'.join(lines), 'tabs': refs, 'pairs': pairs}
";

#[test]
fn each_section_keeps_its_setup_and_its_own_effects() {
    let findings = analyze(REPORT, 3).unwrap();
    let plan = &findings[0].plans[0];
    let ranges: Vec<_> = plan.iter().map(|o| (o.start, o.end)).collect();
    assert_eq!(ranges, [(8, 12), (14, 19), (21, 36), (38, 47)], "{plan:?}");
    assert!(plan
        .iter()
        .all(|o| o.appends_to.as_deref() == Some("lines")));
    assert!(plan[0].outputs.is_empty() && plan[1].outputs.is_empty());
    assert_eq!(plan[2].outputs, ["refs"]);
    assert_eq!(plan[2].inputs, ["lines", "self", "window"]);
    assert_eq!(plan[3].outputs, ["pairs"]);
    assert!(plan.iter().all(|o| o.hidden.len() >= 2));
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        let guidance = render(&findings, style);
        assert!(guidance.contains("append to lines in place and return refs"));
        assert!(guidance.contains("append to lines in place and return pairs"));
    }
    let json = serde_json::to_value(&findings).unwrap();
    assert_eq!(json[0]["plans"][0][0]["appends_to"], "lines");
}
