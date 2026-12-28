//! Judge each range by itself around `with`, closures, generators and frames.
//!
//! Most tests pair a range that can move with a sibling that cannot. The two
//! differ only in what makes the move unsafe.
use read_that_back::splits::planner::evidence::names::{survey, Range};

/// Get every range that may move, whether or not it would be worth it.
fn movable(source: &str) -> Vec<Range> {
    survey(source).unwrap()
}

#[track_caller]
fn assert_moves(source: &str, start: usize, end: usize) -> Range {
    let found = movable(source);
    found
        .iter()
        .find(|op| (op.start, op.end) == (start, end))
        .unwrap_or_else(|| panic!("no {start}-{end} in {found:?}\n{source}"))
        .clone()
}

/// Check that nothing can take `line` along.
#[track_caller]
fn assert_stays(source: &str, line: usize) {
    for op in movable(source) {
        assert!(!(op.start..=op.end).contains(&line), "{op:?}\n{source}");
    }
}

/// Check that whatever takes `line` along also takes `other`.
#[track_caller]
fn assert_moves_only_with(source: &str, line: usize, other: usize) {
    for op in movable(source) {
        let lines = op.start..=op.end;
        assert!(
            !lines.contains(&line) || lines.contains(&other),
            "{op:?}\n{source}"
        );
    }
}

/// Lines 2 to 4 make a label. `ending` follows them.
fn label(ending: &str) -> String {
    format!(
        "def show(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
{ending}
"
    )
}

#[test]
fn delayed_code_can_read_a_value_that_never_changes_again() {
    for ending in [
        "    return lambda: label",
        "    return (label for _ in item.sizes)",
        "    def later():\n        return label\n    return later",
        "    class Later:\n        text = label\n    return Later()",
    ] {
        assert_moves(&label(ending), 2, 4);
    }
}

#[test]
fn delayed_code_notices_a_later_value() {
    for (delayed, is_done_at_once) in [
        ("lambda size: size < limit and size in sizes", false),
        ("(size < limit for size in sizes)", false),
        ("chain(size < limit for size in sizes)", false),
        ("any(size < limit for size in sizes)", true),
        ("sorted(sizes, key=lambda size: size < limit)", true),
    ] {
        let source = |name: &str| {
            format!(
                "def show(item):
    base = item.base
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = {delayed}
    item.start(fits)
    {name} = item.limit
    return check(fits, {name})
"
            )
        };
        assert_moves(&source("other"), 2, 6);
        if is_done_at_once {
            assert_moves(&source("limit"), 2, 6);
        } else {
            assert_moves_only_with(&source("limit"), 6, 8);
        }
    }
}

#[test]
fn a_new_value_stays_with_the_closure_that_reads_it() {
    let source = |name: &str| {
        format!(
            "def show(item, emit):
    {name} = item.name
    emit(lambda: {name})
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    return emit(label)
"
        )
    };
    assert_moves(&source("title"), 4, 6);
    assert_moves_only_with(&source("label"), 6, 3);
}

#[test]
fn a_function_that_calls_itself_notices_its_replacement() {
    let source = |ending: &str| {
        format!(
            "def show(item):
    base = item.base
    limit = base * 2
    def count(size):
        return 1 if size > limit else count(size + 1)
{ending}
    return count(item.size)
"
        )
    };
    assert_moves(&source("    item.close()"), 2, 5);
    // Every inner call goes through the cache, unless a helper made `count`.
    let found = movable(&source("    count = cache(count)"));
    assert!(!found.iter().any(|op| op.end == 5), "{found:?}");
}

#[test]
fn a_class_that_names_itself_notices_its_replacement() {
    let source = |ending: &str| {
        format!(
            "def show(item):
    base = item.base
    limit = base * 2
    class Size:
        top = limit
        def grow(self):
            return Size()
{ending}
    return Size
"
        )
    };
    assert_moves(&source("    item.close()"), 2, 7);
    let replaced = source("    Size = register(Size)");
    assert_moves_only_with(&replaced, 4, 8);
    assert_moves(&replaced, 2, 8);
}

#[test]
fn a_generator_that_writes_later_stays() {
    let source = |value: &str| {
        format!(
            "def show(item):
    base = item.base
    limit = base * 2
    sizes = ({value} for size in item.sizes if size < limit)
    item.start(sizes)
    return check(sizes, last)
"
        )
    };
    assert_moves(&source("size"), 2, 4);
    assert_moves_only_with(&source("(last := size)"), 4, 6);
}

#[test]
fn a_generator_that_replaces_an_earlier_value_later_stays() {
    let source = |value: &str| {
        format!(
            "def show(item, last):
    base = item.base
    limit = base * 2
    sizes = ({value} for size in item.sizes if size < limit)
    item.start(sizes)
    return check(sizes, last)
"
        )
    };
    assert_moves(&source("size"), 2, 5);
    assert_stays(&source("(last := size)"), 4);
}

#[test]
fn a_closure_notices_the_end_of_its_error_name() {
    let source = |reads: &str| {
        format!(
            "def show(item):
    check = None
    try:
        item.run()
    except OSError as error:
        base = item.base
        limit = base * 2
        check = lambda: fix({reads}, limit)
        item.start(check)
    return check
"
        )
    };
    assert_moves(&source("item"), 6, 9);
    // `error` has no value when `check` runs. A helper would keep one alive.
    let source = source("error");
    assert_moves_only_with(&source, 8, 5);
    assert_moves(&source, 3, 10);
}

#[test]
fn leaving_an_error_handler_early_ends_its_error_name() {
    for exit in ["continue", "break"] {
        let source = |name: &str| {
            format!(
                "def show(items, error):
    for item in items:
        base = item.base
        try:
            emit(base)
        except OSError as {name}:
            log({name})
            {exit}
    return check(error)
"
            )
        };
        assert_moves(&source("problem"), 2, 8);
        assert_moves_only_with(&source("error"), 2, 9);
    }
}

#[test]
fn an_outer_handler_notices_a_name_that_lost_its_value() {
    let source = |name: &str| {
        format!(
            "def show(item, error):
    try:
        base = item.base
        label = base.strip()
        try:
            emit(label)
        except OSError as {name}:
            item.close()
        finish(label)
    except ValueError:
        report(error)
    return item
"
        )
    };
    assert_moves(&source("problem"), 3, 9);
    // If `finish` fails, `error` has no value. The caller of a helper has one.
    let source = source("error");
    assert_moves_only_with(&source, 5, 10);
    assert_moves(&source, 2, 11);
}

#[test]
fn a_nested_function_moves_only_with_the_variable_it_replaces() {
    let source = |ending: &str| {
        format!(
            "def show(item):
    count = 0
    def add(size):
        nonlocal count
        count += size
        return count
    sizes = item.sizes
    totals = [add(size) for size in sizes]
    return check(totals, {ending})
"
        )
    };
    let op = assert_moves(&source("item"), 2, 8);
    assert_eq!(op.outputs, ["totals"]);
    assert!(op.evidence.forgotten.contains(&"count".to_owned()));
    assert_moves_only_with(&source("count"), 2, 9);
}

#[test]
fn names_of_a_nested_function_are_not_names_of_its_parent() {
    // The parameter `raw` and the local `clean` only look like ours.
    let own = "    def later(raw):
        clean = raw.name
        return clean
    return later(label), lambda raw: raw";
    let op = assert_moves(&label(own), 2, 4);
    assert_eq!(op.evidence.forgotten, ["clean", "raw"]);
    assert_eq!(op.outputs, ["label"]);

    // This one is ours, so the caller needs it back.
    let ours = "    def later(raw):
        return clean
    return later(label), lambda raw: raw";
    for op in movable(&label(ours)) {
        assert!(op.end > 4 || !op.evidence.forgotten.contains(&"clean".to_owned()));
    }
}

#[test]
fn a_helper_cannot_see_the_variables_around_a_nested_function() {
    let source = |name: &str| {
        format!(
            "def outer(prefix):
    def show(item):
        raw = item.code
        clean = {name} + raw
        label = clean.upper()
        return check(label)
    return show
"
        )
    };
    assert_moves(&source("PREFIX"), 3, 5);
    for op in movable(&source("prefix")) {
        assert!(op.start == 2 || !(op.start..=op.end).contains(&4), "{op:?}");
    }
}

#[test]
fn ranges_in_around_and_next_to_a_with_can_move() {
    let inside = "def show(item, lock):
    with lock:
        raw = item.code
        clean = raw.strip()
        label = clean.upper()
        return check(label)
";
    assert_moves(inside, 3, 5);
    let around = "def show(item, reader):
    path = item.path
    with reader(path) as source:
        text = source.read()
    return check(text)
";
    let op = assert_moves(around, 2, 4);
    assert_eq!(op.evidence.forgotten, ["path", "source"]);
    assert_moves(
        &label("    with item.lock:\n        return check(label)"),
        2,
        4,
    );
}

#[test]
fn a_with_that_hides_an_error_still_shows_partial_work() {
    let source = |ending: &str| {
        format!(
            "def show(item, guard):
    total = 0
    with guard():
        base = item.base
        limit = base * 2
        total = min(limit, 9)
{ending}
        emit(total)
    return check(total)
"
        )
    };
    // Every error comes before the only new value.
    assert_moves(&source("        item.done = True"), 4, 6);
    // An error in the last line leaves the new total behind.
    let found = movable(&source("        total += item.extra"));
    assert!(
        !found
            .iter()
            .any(|op| (4..7).contains(&op.start) && op.end == 7),
        "{found:?}"
    );
    // The old total is still there if the body fails.
    let around = |setup: &str| {
        format!(
            "def show(item, guard):
    {setup}
    base = item.base
    limit = base * 2
    with guard():
        total = min(limit, item.size)
    return check(total)
"
        )
    };
    assert_moves(&around("item.start()"), 3, 6);
    let found = movable(&around("total = 0"));
    assert!(!found
        .iter()
        .any(|op| (3..6).contains(&op.start) && op.end == 6));
}

#[test]
fn a_value_that_a_with_may_fail_to_replace_is_still_needed() {
    let source = |name: &str| {
        format!(
            "def show(item, guard):
    raw = item.code
    clean = raw.strip()
    total = clean.size
    with guard():
        {name} = measure(item)
    return check(total)
"
        )
    };
    // The helper gives `total` back if that is the only value it can have.
    assert_eq!(assert_moves(&source("limit"), 2, 4).outputs, ["total"]);
    // Here `guard` can hide an error of `measure`. The first total then stays.
    assert_moves_only_with(&source("total"), 4, 5);
}

#[test]
fn a_value_that_a_with_may_fail_to_give_is_not_an_argument() {
    let source = |start: &str| {
        format!(
            "def show(item, guard):
    {start}
    with guard():
        raw = item.code
    base = item.base
    limit = base * 2
    if limit > 3:
        emit(raw)
    return check(item)
"
        )
    };
    // `guard` can hide an error, so `raw` may have no value after it. That is
    // only a problem if the limit is high. An argument is always read.
    assert_moves_only_with(&source("item.start()"), 8, 4);
    assert_moves(&source("raw = None"), 5, 8);
}

#[test]
fn a_loop_in_a_with_can_fail_after_its_first_turn() {
    let source = |line: &str| {
        format!(
            "def show(item, guard):
    total = 0
    with guard():
        base = item.base
        limit = base * 2
        for size in item.sizes:
            {line}
    return check(total)
"
        )
    };
    assert_moves(&source("emit(min(limit, size))"), 4, 7);
    let source = source("total = min(limit, size)");
    assert_moves_only_with(&source, 6, 3);
    assert_moves(&source, 2, 7);
}

#[test]
fn only_the_part_that_needs_the_frame_stays() {
    for (header, line) in [
        ("def", "yield label"),
        ("def", "yield from label"),
        ("async def", "await send(label)"),
        ("async def", "async for part in label: send(part)"),
        ("def", "super().show(label)"),
        ("def", "send(__class__, label)"),
        ("def", "send(sys._getframe(1), label)"),
        ("def", "warnings.warn(label, stacklevel=2)"),
        ("def", "warnings.warn(label, Warning, 2)"),
    ] {
        let source = label(&format!("    {line}\n    return check(label)"));
        let source = source.replacen("def", header, 1);
        assert_moves(&source, 2, 4);
        assert_stays(&source, 5);
        // The same line in the middle of the steps keeps them apart.
        let source = source.replacen(
            "    clean = ",
            &format!("    {}\n    clean = ", line.replace("label", "raw")),
            1,
        );
        assert_stays(&source, 3);
    }
}

#[test]
fn an_async_with_that_never_finishes_still_waits() {
    let source = "async def show(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    if item.closed:
        async with item.lock:
            raise ValueError(label)
    return check(label)
";
    assert_moves(source, 2, 4);
    assert_stays(source, 6);
}

#[test]
fn explicit_arguments_do_not_need_the_frame() {
    for value in [
        "super(Child, item).code",
        "vars(item)['code']",
        "dir(item)[0]",
    ] {
        let source = label("    return check(label)").replace("item.code", value);
        assert_moves(&source, 2, 4);
    }
}

#[test]
fn a_global_can_be_read_but_not_replaced_elsewhere() {
    let source = |name: &str| {
        format!(
            "def show(item):
    global LIMIT
    base = LIMIT + item.base
    limit = base * 2
    {name} = limit + 1
    return check({name})
"
        )
    };
    assert_moves(&source("size"), 3, 5);
    assert_stays(&source("LIMIT"), 5);
    let nested = "def outer(item):
    limit = 0
    def show(size):
        nonlocal limit
        base = limit + size
        total = base * 2
        best = total + 1
        limit = best
        return check(best)
    return show, limit
";
    assert_moves_only_with(nested, 5, 2);
}

#[test]
fn a_helper_cannot_delete_for_its_caller() {
    let source = "def show(item, cache):
    raw = item.code
    clean = cache.find(raw)
    del cache
    label = clean.upper()
    return check(label)
";
    assert_stays(source, 4);
}

#[test]
fn looking_up_every_local_silences_the_function() {
    for call in ["locals()", "vars()", "dir()", "eval(label)", "exec(label)"] {
        let source = label(&format!("    return check({call})"));
        assert!(movable(&source).is_empty(), "{call}");
    }
    let source = label("    return sys._getframe().f_locals");
    assert!(movable(&source).is_empty());
}
