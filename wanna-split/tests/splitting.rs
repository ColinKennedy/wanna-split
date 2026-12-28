//! Check what a split says about `return`, `raise` and everything that crosses.

use std::path::Path;

use wanna_split::codes::Code;
use wanna_split::report::{describe, explain, to_text};
use wanna_split::score::{score_source, Score, Settings};
use wanna_split::splits::{Returns, Split, CLEAN_CONFIDENCE};

fn score(source: &str) -> Score {
    let settings = Settings {
        soft_limit: 0.0,
        ..Settings::default()
    };

    score_source(source, &settings).unwrap().remove(0)
}

/// Get the recommended split that holds `text`.
fn find(source: &str, text: &str) -> Option<Split> {
    score(source)
        .splits
        .into_iter()
        .find(|split| source[split.range].contains(text))
}

/// Fail if a clean split starts at `first` and stops before `rest`.
fn assert_not_clean(source: &str, first: &str, rest: &str) {
    for split in score(source).splits {
        let text = &source[split.range];

        assert!(
            split.confidence < CLEAN_CONFIDENCE || !text.contains(first) || text.contains(rest),
            "{split:?}"
        );
    }
}

const PUBLISH: &str = "
    names = set()
    for item in items:
        if item.is_ready and item.name and item.size > 10:
            names.add(item.name.strip().lower().title())

    with open(path, 'w') as handler:
        for name in sorted(names):
            handler.write(name + 'line' + suffix)
";

fn before_publishing(start: &str) -> String {
    format!("def f(items, path, suffix, package):\n{start}{PUBLISH}")
}

#[test]
fn carries_on_unless_a_checked_value_is_returned() {
    for check in ["if url:", "if url is not None:", "if not (url is None):"] {
        let source = before_publishing(&format!(
            "    try:
        url = package.revision['push_url'].strip().lower()
        {check}
            return url
    except KeyError:
        raise LookupError('No push URL', package.name)
    except TypeError:
        pass
"
        ));
        let split = find(&source, "push_url").unwrap();

        assert_eq!(split.returns, Returns::IfNotNone);
        assert_eq!(split.code, Code::ReturnsEarly);
        assert_eq!(split.inputs, ["package"]);
        assert!(split.outputs.is_empty() && split.raises);
        assert!(split.confidence >= CLEAN_CONFIDENCE);
    }
}

#[test]
fn never_trusts_a_result_that_can_be_none() {
    for (check, result) in [
        ("if is_cached:", "url"),
        ("if url:", "other"),
        (
            "if url:\n            url = package.find()\n        if is_cached:",
            "url",
        ),
        ("if is_cached:", "None"),
        ("if is_cached:", ""),
    ] {
        let source = before_publishing(&format!(
            "    for part in package.parts:
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        {check}
            return {result}
"
        ));

        for split in score(&source).splits {
            assert_ne!(split.returns, Returns::IfNotNone, "{check} {result}");
            assert_ne!(split.returns, Returns::Always, "{check} {result}");
        }

        assert_not_clean(&source, "return", "handler.write");
    }
}

#[test]
fn asks_for_a_signal_when_the_result_can_be_none() {
    let steps = "            show(part.name, part.size, 'is', 'not', 'ready', 'for', 'this')\n";
    let source = before_publishing(&format!(
        "    for part in package.parts:
        label = part.name.strip().lower()
        color = part.color.strip().lower()
        shape = part.shape.strip().lower()
        if part.is_done(label, color, shape):
{}            return part.result
",
        steps.repeat(8)
    ));
    let split = find(&source, "part.result").unwrap();

    assert_eq!(split.returns, Returns::WithSignal);
    assert!(split.confidence < CLEAN_CONFIDENCE);
}

#[test]
fn never_moves_an_early_return_with_values_that_come_out() {
    let source = "\
def f(package):
    text = package.read('some', 'long', 'file', 'name').strip().lower()
    if not text:
        return False

    show('Read the text of', package.name, 'which is', text.title())
    save(text, 'some', 'report', 'folder', 'file.txt')
";

    assert_not_clean(source, "return False", "show(");
    assert!(score(source)
        .splits
        .iter()
        .all(|split| split.returns == Returns::Never || split.outputs.is_empty()));
}

#[test]
fn returns_the_result_when_nothing_carries_on() {
    let source = "\
def f(items, is_short, suffix):
    if is_short:
        names = [item.name.strip().lower() for item in items if item.is_ready]
        if not names:
            raise ValueError('There are no names')
        return suffix.join(names).title()

    show('This one takes a while', len(items), 'items to go')
    return [item.describe(suffix, 'in', 'full') for item in items]
";
    let split = find(source, "raise").unwrap();

    assert_eq!(split.returns, Returns::Always);
    assert_eq!(split.code, Code::ReturnsAlways);
    assert_eq!(split.inputs, ["items", "suffix"]);
}

#[test]
fn knows_that_some_blocks_carry_on_after_every_return() {
    for block in [
        "    while package.is_open:\n        while True:\n            if package.has('text'):\n                break\n            return package.read('text', 'now')",
        "    match package.kind:\n        case 'wheel':\n            return package.read('wheel', 'now')\n        case 'egg':\n            return package.read('egg', 'then')",
        "    with suppress(KeyError):\n        name = package.names['first'].strip().lower()\n        return package.read(name, 'now')",
        "    with package.connect('some', 'server') as server:\n        name = package.names['first'].strip().lower()\n        return server.read(name, 'now')",
    ] {
        let source = before_publishing(&format!("{block}\n"));

        assert!(
            score(&source).splits.iter().all(|split| {
                split.returns != Returns::Always || source[split.range].contains("handler.write")
            }),
            "{block}"
        );
    }
}

#[test]
fn needs_no_old_value_when_the_other_paths_leave() {
    let source = "\
def f(package, count):
    count = 0
    try:
        count = package.read('some', 'long', 'number').strip().lower()
    except KeyError:
        raise LookupError('There is no number in', package.name)

    show('The number of', package.name, 'is', count, 'or', count + 1)
    save(count, 'some', 'report', 'folder', 'file.txt')
";
    let split = find(source, "except KeyError").unwrap();

    assert_eq!(split.inputs, ["package"]);
    assert_eq!(split.outputs, ["count"]);

    // Here the error is caught, so the old value is still in use.
    let source = source.replace("raise LookupError", "show");
    let split = find(&source, "except KeyError").unwrap();

    assert!(split.inputs.contains(&"count".to_string()) || source[split.range].contains("= 0"));
}

#[test]
fn never_loses_a_value_that_an_error_handler_reads() {
    let source = "\
def f(package):
    stage = 'start'
    try:
        stage = package.next_stage('some', 'long', 'name').strip().lower()
        text = package.read('some', 'other', 'name').strip().lower()
        package.save(text, 'some', 'report', 'folder', 'file.txt')
    except KeyError:
        show('It failed during', stage, 'of', package.name)
";

    assert_not_clean(source, "stage = package", "show(");

    let source = source
        .replace("except KeyError", "finally")
        .replace("package.save(", "return package.save(");
    assert_not_clean(&source, "stage = package", "show(");
}

#[test]
fn finds_checks_that_only_raise() {
    let source = before_publishing(
        "    if not package.is_valid:
        raise ValueError('The package is not valid', package)
    if not suffix and not path.exists():
        raise ValueError('There is nothing to write for', path)
",
    );
    let split = find(&source, "not valid").unwrap();

    assert_eq!(split.code, Code::OnlyChecks);
    assert!(split.outputs.is_empty() && split.moved.is_empty());
    assert!(split.confidence >= CLEAN_CONFIDENCE);
}

#[test]
fn flags_a_variable_that_may_have_no_value() {
    let source = "\
def f(package, kind):
    if kind == 'full':
        text = package.read('some', 'long', 'name').strip().lower().replace('old', 'new')
    elif kind == 'short':
        text = package.describe('in', 'full', 'detail').strip().lower().replace('old', 'new')

    show('Finished reading', package.name, 'and', package.version)
    show('It has', package.size, 'bytes and', package.count, 'parts')
    save(text, 'some', 'report', 'folder', 'file.txt', 'in', 'full')
";
    let split = find(source, "elif").unwrap();

    assert_eq!(split.outputs, ["text"]);
    assert_eq!(split.unset, ["text"]);
    assert!(split.confidence < CLEAN_CONFIDENCE);
}

#[test]
fn keeps_a_nested_function_with_the_variables_it_shares() {
    let source = "\
def f(sizes, limit):
    def fits(size):
        return size <= limit

    show('These fit at first', [size for size in sizes if fits(size)])
    limit = limit * 2 + len(sizes) + sizes[0] + sizes[1] + sizes[2]
    show('Raised the limit because', len(sizes), 'did not fit yet')

    show('These fit now', [size for size in sizes if fits(size)])
";

    // Alone, a new limit would never reach `fits`.
    for split in score(source).splits {
        let text = &source[split.range];

        assert!(!text.contains("limit = limit") || text.contains("def fits"));
    }

    let source = "\
def f(lines, start):
    count = start

    def advance():
        nonlocal count
        count += 1
        return count

    for line in lines:
        show(advance(), line.strip().lower(), 'is', 'the', 'next', 'line')

    show('The final count is', count, 'after starting from', start)
";
    let text = |split: &Split| source[split.range].to_string();

    for split in score(source).splits {
        let has_function = text(&split).contains("nonlocal");
        assert_eq!(has_function, text(&split).contains("count = start"));
        assert_eq!(has_function, text(&split).contains("final count"));
    }
}

#[test]
fn never_moves_a_new_value_away_from_its_global() {
    let source = "\
def f(events):
    global CURRENT
    show('Moving on from', CURRENT, 'with', len(events), 'events')

    for event in events:
        CURRENT = event.name.strip().lower().replace('old', 'new')
        show('Now at', event.name, 'which takes', event.duration, 'seconds')
";

    assert!(find(source, "CURRENT = ").is_none());
}

#[test]
fn says_to_await_an_async_split() {
    let source = "\
async def f(items, path):
    names = set()
    async for item in items:
        if item.is_ready and item.name and item.size > 10:
            names.add(item.name.strip().lower().title())

    with open(path, 'w') as handler:
        for name in sorted(names):
            handler.write(name + 'line' + 'suffix')
";

    assert!(find(source, "async for").unwrap().awaits);
    assert!(!find(source, "handler.write").unwrap().awaits);
}

#[test]
fn puts_the_code_after_the_line_of_every_finding() {
    let source = before_publishing("    show('Hello', 'to', 'everyone')\n");
    let entry = describe(Path::new("a.py"), &source, &score(&source));
    let text = to_text(&entry, false);
    let findings: Vec<_> = text.lines().filter(|line| !line.starts_with(' ')).collect();

    assert_eq!(findings.len(), 1 + entry.splits.len());
    assert!(findings[0].starts_with("a.py:1: WS101 f (lines 1-11) takes "));

    for (line, split) in findings[1..].iter().zip(&entry.splits) {
        assert!(line.starts_with(&format!(
            "a.py:{first}: {code} lines {first}-{last} could be a new function (confidence ",
            first = split.first_line,
            last = split.last_line,
            code = split.code
        )));
    }

    let json = serde_json::json!(entry);
    assert_eq!(json["code"], "WS101");
    assert_eq!(json["splits"][0]["code"], entry.splits[0].code);
}

#[test]
fn explains_only_what_was_reported() {
    let source = before_publishing("    show('Hello', 'to', 'everyone')\n");
    let entry = describe(Path::new("a.py"), &source, &score(&source));
    let text = explain(&[entry]).unwrap();

    assert!(text.contains("\nWS101 ") && text.contains("\nWS201 "));
    assert!(!text.contains("WS102") && !text.contains("WS207"));
    assert!(text.contains("\nneeds: ") && !text.contains("\ncaller must: "));
    assert!(explain(&[]).is_none());
}

#[test]
fn never_changes_what_a_code_is_called() {
    let names: Vec<_> = Code::ALL.iter().map(|code| code.name()).collect();

    assert_eq!(
        names,
        [
            "WS101", "WS102", "WS201", "WS202", "WS203", "WS204", "WS205", "WS206", "WS207",
            "WS208", "WS209", "WS210", "WS211", "WS212", "WS213"
        ]
    );
}

#[test]
fn knows_that_suppress_lets_other_errors_through() {
    let source = before_publishing(
        "    try:
        with suppress(KeyError):
            raise ValueError('Something', 'went', 'wrong', 'in', package)
    except ValueError:
        label = package.name.strip().lower().title()
        show('It failed for', label, 'after', package.count, 'tries', suffix)

",
    );
    let split = find(&source, "suppress").unwrap();

    // Only the handler reads `suffix`, and only an error that got out runs it.
    assert_eq!(split.inputs, ["package", "suffix"]);
}

const BUMP: &str = "\
def f(package, arguments):
    paths = arguments.additional_paths
    pre_build = build(package, paths, 'pre_bump_build_path', RuntimeError)
    pre_tests = run_tests(package, paths)
    error = ''
    post_build = 'Not run'
    post_tests = 'Not run'
    try:
        bump_package_file(package, arguments)
        package = finder.get_nearest_rez_package(finder.get_package_root(package))
    except Exception:
        error = 'Bumping package \"{}\" failed.'.format(package.name)
        LOGGER.warning('Package \"%s\" bump failed.', package)
    else:
        post_build = build(package, paths, 'post_bump_build_path', Exception)
        post_tests = run_tests(package, paths)
    results = Results(pre_build, pre_tests, post_build, post_tests)
    return error, results
";

#[test]
fn moves_starting_values_along_with_the_code_that_replaces_them() {
    let split = find(BUMP, "except Exception").unwrap();
    let text = &BUMP[split.range];

    assert!(text.starts_with("error = ''") && text.ends_with("return error, results"));
    assert_eq!(
        split.inputs,
        ["arguments", "package", "paths", "pre_build", "pre_tests"]
    );
    // `package` gets another value here, but the caller still passes it.
    assert_eq!(
        split.moved,
        ["error", "post_build", "post_tests", "results"]
    );
    assert!(split.confidence >= CLEAN_CONFIDENCE);
}

#[test]
fn never_leaves_only_a_wrapper_behind() {
    for split in score(BUMP).splits {
        assert!(!BUMP[split.range].contains("paths = arguments"));
    }
}
