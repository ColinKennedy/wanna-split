//! Check the candidate boundaries before the planner ranks or rejects them.

use super::{Returns, Split, Subject, CLEAN_CONFIDENCE};
use crate::{codes::Code, dataflow, functions::find_functions};
use ruff_python_parser::parse_module;
use ruff_text_size::TextSize;

fn candidates(source: &str) -> Vec<Split> {
    let parsed = parse_module(source).unwrap();
    let function = find_functions(&parsed.syntax().body)[0].node;
    let flow = dataflow::trace_for_planning(function);
    let subject = Subject::new(source, &flow);
    flow.blocks
        .iter()
        .flat_map(|block| subject.find_candidates(block))
        .collect()
}

/// Ask about exactly these statements. A larger range may avoid the problem
/// by moving the code that observes a change along with the change.
fn candidate(source: &str, first: usize, last: usize) -> Option<Split> {
    let line = |offset: TextSize| 1 + source[..offset.to_usize()].matches('\n').count();
    candidates(source)
        .into_iter()
        .find(|split| line(split.range.start()) == first && line(split.range.end()) == last)
}

fn before_publishing(block: &str) -> Split {
    let source = format!("def f(package, path, suffix):\n{block}\n\n    publish(path, suffix)\n");
    candidate(&source, 2, 1 + block.lines().count()).unwrap_or_else(|| panic!("{block}"))
}

#[test]
fn carries_on_unless_a_checked_value_is_returned() {
    for check in ["if url:", "if url is not None:", "if not (url is None):"] {
        let split = before_publishing(&format!(
            "    try:
        url = package.revision['push_url'].strip().lower()
        {check}
            return url
    except KeyError:
        raise LookupError('No push URL', package.name)
    except TypeError:
        pass"
        ));

        assert_eq!(split.returns, Returns::IfNotNone);
        assert_eq!(split.code, Code::ReturnsEarly);
        assert_eq!(split.inputs, ["package"]);
        assert!(split.outputs.is_empty() && split.raises);
        assert!(split.confidence >= CLEAN_CONFIDENCE);
    }
}

#[test]
fn a_result_that_may_be_none_needs_a_separate_signal() {
    for (check, result) in [
        ("if is_cached:", "url"),
        ("if url:", "other"),
        (
            "if url:\n            url = package.find()\n        if is_cached:",
            "url",
        ),
        ("if is_cached:", "None"),
        ("if is_cached:", ""),
        ("if part.is_done(url):", "part.result"),
    ] {
        let split = before_publishing(&format!(
            "    for part in package.parts:
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        {check}
            return {result}"
        ));

        assert_eq!(split.returns, Returns::WithSignal, "{check} {result}");
        assert_eq!(split.code, Code::ReturnsEarlyWithSignal);
        assert!(split.confidence < CLEAN_CONFIDENCE);
    }
}

#[test]
fn an_early_return_cannot_also_give_back_a_value_for_the_caller() {
    let source = "\
def f(package):
    text = package.read().strip().lower()
    if not text:
        return False
    save(text)
";
    assert!(candidate(source, 2, 4).is_none());
    let guard = candidate(source, 3, 4).unwrap();
    assert_eq!(guard.returns, Returns::IfNotNone);
    assert!(guard.outputs.is_empty());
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
    let split = candidate(source, 3, 6).unwrap();

    assert_eq!(split.returns, Returns::Always);
    assert_eq!(split.code, Code::ReturnsAlways);
    assert_eq!(split.inputs, ["items", "suffix"]);
}

#[test]
fn some_blocks_can_carry_on_despite_their_returns() {
    for block in [
        "    while package.is_open:\n        while True:\n            if package.has('text'):\n                break\n            return package.read('text', 'now')",
        "    match package.kind:\n        case 'wheel':\n            return package.read('wheel', 'now')\n        case 'egg':\n            return package.read('egg', 'then')",
        "    with suppress(KeyError):\n        name = package.names['first'].strip().lower()\n        return package.read(name, 'now')",
        "    with package.connect('some', 'server') as server:\n        name = package.names['first'].strip().lower()\n        return server.read(name, 'now')",
    ] {
        assert_eq!(before_publishing(block).returns, Returns::WithSignal, "{block}");
    }
}

#[test]
fn finds_checks_that_only_raise() {
    let split = before_publishing(
        "    if not package.is_valid:
        raise ValueError('The package is not valid', package)
    if not suffix and not path.exists():
        raise ValueError('There is nothing to write for', path)",
    );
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
    let split = candidate(source, 2, 5).unwrap();

    assert_eq!(split.outputs, ["text"]);
    assert_eq!(split.unset, ["text"]);
    assert!(split.confidence < CLEAN_CONFIDENCE);
}

#[test]
fn distinguishes_async_work_from_ordinary_statements() {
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

    assert!(candidate(source, 2, 5).unwrap().awaits);
    assert!(!candidate(source, 7, 9).unwrap().awaits);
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
    let split = candidate(BUMP, 5, 18).unwrap();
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

fn scan(body: &str, result: &str) -> String {
    format!("def scan(text, pos, words, error):\n{body}\n    return {result}\n")
}

#[test]
fn an_object_is_shared_but_a_new_value_comes_back() {
    let source = scan(
        "    start = text.index('start of the word', pos)
    stop = text.index('end of the word', start)
    word = text[start:stop].strip().lower()
    words.append(word)
    pos += len(word) + stop - start",
        "words, pos",
    );
    let split = candidate(&source, 2, 6).unwrap();
    assert_eq!(split.inputs, ["pos", "text", "words"]);
    assert_eq!(split.outputs, ["pos"]);
    assert_eq!(split.updated, ["pos", "words"]);
}
