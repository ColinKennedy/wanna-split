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

const FORMS: &str = "def register(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()
";

#[test]
fn sibling_forms_close_at_their_own_actions_before_any_common_fields() {
    for source in [
        FORMS.to_owned(),
        FORMS.replace(
            "    prices.field('units'",
            "    prices.field('user', label='Name')\n    prices.field('units'",
        ),
        FORMS.replace(
            "    prices.field('units'",
            "    stats.add('start')\n    stats.add('end')\n    prices.field('units'",
        ),
        FORMS
            .replace("field(", "column(")
            .replace("submit(handler=", "bind(callback="),
    ] {
        let findings = analyze(&source, 1).unwrap();
        let [first, second] = findings[0].plans[0].as_slice() else {
            panic!("{findings:?}");
        };
        for (op, owner, range) in [(first, "prices", (4, 7)), (second, "weather", (8, 10))] {
            assert_eq!((op.start, op.end), range);
            assert_eq!(op.inputs, [owner]);
            assert_eq!(op.mutates, [owner]);
            assert!(op.outputs.is_empty() && op.reuse.is_none());
        }
    }
}

#[test]
fn simple_tables_or_incomplete_and_unrelated_declarations_stay_inline() {
    let table = FORMS
        .replace(", required=True", "")
        .replace(", default=DEFAULT_SIZE", "");
    for source in [
        table,
        FORMS.replace("    weather.field('city', label='City')\n", ""),
        FORMS.replace("    weather.submit(handler=forecast)\n", ""),
        FORMS.replace("submit(handler=forecast)", "flush(handler=forecast)"),
        FORMS.replace("handler=forecast", "handler=quote"),
        FORMS.replace("handler=forecast", "handler=weather"),
        FORMS.replace("handler=forecast", "handler=get_handler()"),
        FORMS.replace("panels.create('forecast')", "other.create('forecast')"),
        FORMS.replace("panels.create('forecast')", "prices"),
        FORMS.replace("panels.create('forecast')", "panels.create('store')"),
        FORMS.replace("DEFAULT_SIZE", "panels"),
        FORMS.replace("required=True", "**options"),
        FORMS.replace("label='Country'", "label=translate('Country')"),
        FORMS.replace("weather.field('city'", "audit()\n    weather.field('city'"),
        FORMS.replace(
            "prices.submit(handler=quote)",
            "prices.submit(handler=quote); audit()",
        ),
        FORMS.replace("register(panels)", "register(panels, prices)"),
        FORMS.replace("weather = panels", "inspect(prices)\n    weather = panels"),
        FORMS.replace(
            "weather = panels",
            "panels = another()\n    weather = panels",
        ),
    ] {
        for finding in analyze(&source, 3).unwrap() {
            for op in finding.plans.iter().flatten() {
                assert!(op.mutates.is_empty(), "{op:?}\n{source}");
            }
        }
    }
}
