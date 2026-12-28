//! Distinguish self-contained configuration policy from ordinary assignments.
use read_that_back::splits::planner::analyze;

const BUILD: &str = "def build(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)
";

#[test]
fn isolate_an_external_policy_without_exporting_a_comprehension_binding() {
    for source in [
        BUILD.to_owned(),
        BUILD.replace("and pkg.flags", "if pkg.flags"),
    ] {
        let findings = analyze(&source, 1).unwrap();
        let [finding] = findings.as_slice() else {
            panic!("{findings:?}");
        };
        let op = &finding.plans[0][0];
        assert_eq!((op.start, op.end), (2, 6), "{op:?}");
        assert!(op.inputs.is_empty() && op.outputs.is_empty() && op.hidden.is_empty());
        assert!(!op.checks && op.appends_to.is_none());
    }
}

fn no_setup(source: &str) {
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert_ne!(op.start, 2, "{op:?}\n{source}");
        }
    }
}

#[test]
fn simple_filters_and_captured_or_unrelated_state_stay_visible() {
    let (policy, caller) = BUILD.split_once("\n\n").unwrap();
    for source in [
        format!("{policy}\n    return request\n"),
        format!("def build(request):\n    compiler.options.packages = [p.title for p in catalog.entries]\n{caller}"),
        format!("def build(request):\n    compiler.options.packages = catalog.entries\n{caller}"),
        BUILD.replace("pkg.title.startswith('ui-')", "pkg.visible"),
        BUILD.replace("pkg.flags['enabled']", "pkg.active"),
        BUILD.replace("pkg.title for", "catalog.title for"),
        BUILD.replace("pkg.flags['enabled']", "defaults.flags['enabled']"),
        BUILD.replace("pkg.flags['enabled']", "pkg.flags[request.key]"),
        BUILD.replace("catalog.entries", "request.entries"),
        BUILD.replace("catalog.entries", "compiler.options.packages"),
        BUILD.replace("compiler.options", "request.options"),
        BUILD.replace("compiler.options", "get_compiler().options"),
        BUILD.replace(
            "compiler.options.packages =",
            "backup = compiler.options.packages =",
        ),
        BUILD.replace("compiler.options.packages =", "packages ="),
        BUILD.replace("pkg.title for", "(last := pkg.title) for"),
        BUILD.replace("catalog.entries", "catalog.entries for sub in pkg.items"),
    ] {
        no_setup(&source);
    }
}
