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
fn needs_no_old_value_when_the_other_paths_leave() {
    let source = "\
def f(package, count):
    count = 0
    try:
        count = package.read().strip().lower()
    except KeyError:
        raise LookupError('Missing number', package.name)
    save(count)
";
    let split = candidate(source, 3, 6).unwrap();
    assert_eq!(split.inputs, ["package"]);
    assert_eq!(split.outputs, ["count"]);

    // A handler that continues still needs the old count unless the default moves too.
    let source = source.replace("raise LookupError", "show");
    assert_eq!(
        candidate(&source, 3, 6).unwrap().inputs,
        ["count", "package"]
    );
    assert_eq!(candidate(&source, 2, 6).unwrap().inputs, ["package"]);
}

#[test]
fn never_loses_a_value_that_an_error_handler_reads() {
    let source = "\
def f(package):
    stage = 'start'
    try:
        stage = package.next_stage()
        text = package.read()
        package.save(text)
    except KeyError:
        show('It failed during', stage, 'of', package.name)
";
    assert!(candidate(source, 4, 6).is_none());
    let source = source
        .replace("except KeyError", "finally")
        .replace("package.save(", "return package.save(");
    assert!(candidate(&source, 4, 6).is_none());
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
    for split in candidates(source) {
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
    for split in candidates(source) {
        let text = &source[split.range];
        let has_function = text.contains("nonlocal");
        assert_eq!(has_function, text.contains("count = start"));
        assert_eq!(has_function, text.contains("final count"));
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

    assert!(candidates(source)
        .iter()
        .all(|split| !source[split.range].contains("CURRENT = ")));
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

#[test]
fn ordinary_candidates_cannot_cross_a_yield() {
    for statement in ["yield entry", "yield from entry"] {
        let source = format!("def stream(data):\n    entry = parse(data)\n    {statement}\n");
        assert!(candidate(&source, 2, 2).is_some());
        assert!(candidate(&source, 2, 3).is_none());
        assert!(candidate(&source, 3, 3).is_none());
    }
}

#[test]
fn knows_that_suppress_lets_other_errors_through() {
    let split = before_publishing(
        "    try:
        with suppress(KeyError):
            raise ValueError('Something', 'went', 'wrong', 'in', package)
    except ValueError:
        label = package.name.strip().lower().title()
        show('It failed for', label, 'after', package.count, 'tries', suffix)",
    );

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

#[test]
fn the_planner_never_leaves_only_a_wrapper_behind() {
    for finding in super::planner::analyze(BUMP, 3).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(op.start > 2, "{op:?}");
        }
    }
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

#[test]
fn a_new_value_cannot_get_lost_in_an_error() {
    let source = scan(
        "    try:
        start = text.index('start of the word', pos)
        stop = text.index('end of the word', start)
        pos += stop - start + len(text[start:stop].strip().lower())
        check_the_spelling_of_this_word(text[start:stop].strip().lower())
    except ValueError:
        report_the_position(pos)
        raise",
        "words, pos",
    );
    // A helper that raises cannot give the handler the new position.
    for first in 3..=5 {
        assert!(candidate(&source, first, 6).is_none());
    }

    // When the handler leaves without reading it, the same block can move.
    let source = source.replace(
        "report_the_position(pos)\n        raise",
        "return SpellingError(text)",
    );
    assert_eq!(candidate(&source, 3, 6).unwrap().outputs, ["pos"]);
}

#[test]
fn a_name_that_loses_its_value_stays_where_it_is() {
    let source = |name: &str| {
        scan(
            &format!(
                "    try:
        words.extend(split_into_words(text, pos))
        words.remove(find_the_longest_word(words))
    except ValueError as {name}:
        report_that_there_are_no_words({name}, text, pos)"
            ),
            "words, error",
        )
    };
    // The handler deletes 'error'. A helper would hide that from the caller.
    assert!(candidate(&source("error"), 2, 6).is_none());
    assert!(candidate(&source("problem"), 2, 6).is_some());
}

#[test]
fn leaving_early_does_not_hide_that_a_name_lost_its_value() {
    let source = scan(
        "    for word in split_into_words(text, pos):
        try:
            words.append(check_the_spelling_of_this_word(word))
        except ValueError as error:
            report_that_there_is_a_mistake(error, word, text)
            continue",
        "words, error",
    );
    assert!(candidate(&source, 2, 7).is_none());
    assert!(candidate(&source, 3, 7).is_none());

    let source = scan(
        "    try:
        first_word = find_the_first_word(text, pos)
        del pos
        check_the_spelling_of_this_word(first_word, text)
    except ValueError:
        report_the_position(pos)",
        "words",
    );
    assert!(candidate(&source, 3, 5).is_none());
    assert!(candidate(&source, 4, 5).is_none());
}
