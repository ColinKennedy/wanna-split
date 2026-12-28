//! Lines that a caller should show, although a helper could hold them.
//!
//! Each test changes one detail of a range that is suggested, so only one rule
//! can be the reason for the silence about the other one.
mod common;

use read_that_back::splits::planner::evidence::names;

/// Every range in the first few plans. The function is never too short.
fn ranges(source: &str) -> Vec<(usize, usize)> {
    let findings = common::analyze_longer(source, 5);
    let plans = findings.into_iter().flat_map(|finding| finding.plans);
    plans.flatten().map(|op| (op.start, op.end)).collect()
}

#[track_caller]
fn assert_suggests(source: &str, start: usize, end: usize) {
    let found = ranges(source);
    assert!(found.contains(&(start, end)), "{found:?}\n{source}");
}

/// Check that nobody suggests these lines, although it would be safe.
#[track_caller]
fn assert_keeps(source: &str, start: usize, end: usize) {
    let movable = names::survey(source).unwrap();
    assert!(
        movable.iter().any(|op| (op.start, op.end) == (start, end)),
        "lines {start}-{end} cannot move\n{source}"
    );
    let found = ranges(source);
    assert!(!found.contains(&(start, end)), "{found:?}\n{source}");
}

#[test]
fn a_recursive_call_stays() {
    let source = "def count_bytes(folder, ignored):
    entries = folder.entries
    visible = [entry for entry in entries if entry.name not in ignored]
    total = 0
    for entry in visible:
        if entry.is_folder:
            total += count_links(entry, ignored)
        else:
            total += entry.size
    folder.save(total)
    return total
";
    assert_suggests(source, 2, 9);
    assert_keeps(&source.replace("count_links", "count_bytes"), 2, 9);

    let method = source
        .replace("(folder, ignored)", "(self, folder, ignored)")
        .replace("count_links", "self.count_links");
    assert_suggests(&method, 2, 9);
    assert_keeps(&method.replace("count_links", "count_bytes"), 2, 9);
}

#[test]
fn a_nested_function_that_the_caller_needs_stays() {
    let source = "def read_names(settings, folder):
    raw = settings.pattern
    pattern = compile(raw.strip())
    def read(entry, pattern=pattern):
        return pattern.findall(entry)
    names = [read(entry) for entry in folder]
    settings.close()
    return names
";
    assert_suggests(source, 2, 6);
    // The same lines now give back the function.
    assert_keeps(&source.replace("return names", "return read"), 2, 6);
}

#[test]
fn a_short_with_stays() {
    let source = "def load(path, options):
    with open(path) as source:
        header = source.readline()
        names = header.split(',')
        rows = [row.split(',') for row in source]
        check(names, rows, options)
    options.close()
    return options
";
    assert_keeps(source, 2, 6);
    // The same code on one more line.
    let longer = source.replace("check(", "check(\n            ");
    assert_suggests(&longer, 2, 7);
}

#[test]
fn a_few_lines_inside_a_with_stay() {
    // The three results keep the `with` itself in the caller.
    let source = "def load(path):
    with open(path) as source:
        header = source.readline()
        names = header.split(',')
        rows = [row.split(',') for row in source]
        pairs = [zip(names, row) for row in rows]
        table = [dict(pair) for pair in pairs]
        size = source.tell()
        mode = source.mode
    return table, size, mode
";
    assert_keeps(source, 3, 7);
    let longer = source.replace("dict(pair) for", "dict(pair)\n                 for");
    assert_suggests(&longer, 3, 8);
}

#[test]
fn the_only_branch_that_does_the_work_stays_whole() {
    let source = "def describe(order):
    if order.items:
        prices = [item.price for item in order.items]
        total = sum(prices)
        average = total / len(prices)
        if average > order.limit:
            order.flag(average)
        discount = order.discount
        if discount:
            total = total - discount
        tax = total * order.rate
        if tax < order.least_tax:
            tax = order.least_tax
        shipping = order.shipping
        if total > order.free_shipping:
            shipping = 0
        return Summary(total + shipping, tax, average)
    order.close()
    return Summary(
        total=0,
        tax=0,
        average=0,
    )
";
    // More calls at the start would be other work, so leave the source alone.
    let suggests = |source: &str| {
        let findings = read_that_back::splits::planner::analyze(source, 5).unwrap();
        let mut ops = findings.iter().flat_map(|f| f.plans.iter().flatten());
        ops.any(|op| (op.start, op.end) == (3, 17))
    };
    assert!(suggests(source));
    assert!(!suggests(&source.replace("    order.close()\n", "")));
}

#[test]
fn a_plain_default_comes_along_with_the_branches_that_replace_it() {
    let source = "def assign(package, options):
    owner = None
    if options.fast:
        path = package.path
        document = parse(path)
        owner = document.owner
    else:
        table = scan(package)
        owner = table.owner
    save(package, owner)
    return check(owner)
";
    assert_suggests(source, 2, 9);
    // Nothing reads this value either, but it is not a plain default.
    let unread = source.replace("None", "package.owner");
    assert_keeps(&unread, 2, 9);
}

#[test]
fn a_type_test_that_picks_a_function_keeps_everything() {
    let source = "def chain(*parts):
    wrapped = any(part.is_wrapper for part in parts)
    if wrapped:
        def invoke(value, context):
            return apply(parts, value, context)
    else:
        def invoke(value):
            return apply(parts, value)
    names = []
    for part in parts:
        label = part.label.strip()
        title = label.title()
        if title:
            names.append(title)
    register(invoke, names)
    return invoke
";
    assert_suggests(source, 9, 14);
    let typed = source.replace("part.is_wrapper", "isinstance(part, Wrapper)");
    assert_keeps(&typed, 9, 14);
    assert!(ranges(&typed).is_empty());
}

#[test]
fn a_predicate_over_a_generator_stays() {
    let source = "def publish(package, rules):
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    if any([matches(rule) for rule in rules]):
        label = label.title()
    package.save(label)
    return package
";
    assert_suggests(source, 2, 6);
    let delayed = source.replace(['[', ']'], "");
    assert_keeps(&delayed, 2, 6);
    assert_suggests(&delayed, 2, 4);
}

#[test]
fn a_result_that_a_lambda_reads_later_stays() {
    let source = "def publish(package, queue):
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    queue.add(label)
    return package
";
    assert_suggests(source, 2, 4);
    assert_keeps(&source.replace("add(label", "add(lambda: label"), 2, 4);
}

/// Check that nothing takes `line` along.
#[track_caller]
fn assert_stays(source: &str, line: usize) {
    for (start, end) in ranges(source) {
        assert!(!(start..=end).contains(&line), "{start}-{end}\n{source}");
    }
}

#[test]
fn a_call_that_counts_its_callers_stays() {
    let source = "def read_levels(entries):
    levels = {}
    for entry in entries:
        name, value = entry.split('=')
        key = name.strip()
        if value.isdigit():
            levels[key] = int(value)
        elif value in NAMES:
            levels[key] = NAMES[value]
        else:
            message = describe(key, value)
            warnings.warn(message, Warning)
    configure(levels)
    return levels
";
    assert_suggests(source, 2, 12);
    for call in [
        "warnings.warn(message, Warning, stacklevel=2)",
        "warnings.warn(message, Warning, 2)",
        "report(message, sys._getframe())",
    ] {
        assert_stays(&source.replace("warnings.warn(message, Warning)", call), 12);
    }
}

#[test]
fn a_range_without_an_outcome_is_not_a_step() {
    let source = "def review(item, limit):
    parts = item.parts
    total = 0
    for part in parts:
        total += part.size
    average = total / len(parts)
    item.close()
    return check(item, limit, average)
";
    assert_suggests(source, 2, 6);
    // Nothing reads the average.
    assert_keeps(&source.replace("limit, average", "limit"), 2, 6);
}
