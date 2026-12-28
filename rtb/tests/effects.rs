//! Check updates to values from outside a range, and helpers that give nothing back.
mod common;

use common::analyze_longer;
use read_that_back::score::{score_source, Settings};
use read_that_back::splits::planner::{render, Operation, Style};
use read_that_back::splits::Split;

/// Every operation in every plan.
fn operations(source: &str) -> Vec<Operation> {
    analyze_longer(source, 3)
        .into_iter()
        .flat_map(|finding| finding.plans)
        .flatten()
        .collect()
}

fn covers(source: &str, start: usize, end: usize) -> bool {
    operations(source)
        .iter()
        .any(|op| (op.start, op.end) == (start, end))
}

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
fn private_steps_that_end_in_an_effect_form_one_operation() {
    let ops = operations(TOUCH);
    assert_eq!(ops.len(), 1, "{ops:?}");
    let op = &ops[0];
    assert_eq!((op.start, op.end), (5, 9));
    assert_eq!(op.inputs, ["name", "self"]);
    assert_eq!(op.hidden, ["marker", "path"]);
    assert!(op.outputs.is_empty() && !op.checks);
    assert_eq!(op.changed, ["self"]);
}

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

#[test]
fn an_arbitrary_slice_with_effects_stays_silent() {
    for source in [
        // Only one private name is handed on. This reads fine in the caller.
        TOUCH
            .replace("    marker = join(path, SUFFIX)\n", "")
            .replace("marker", "path"),
        // The caller still needs one of the names.
        TOUCH.replace("return True", "return path"),
        // The last step does not use what the others prepared.
        TOUCH
            .replace("exists(marker)", "self.ready")
            .replace("utime(marker, None)", "log(name)"),
        // Too much would have to be passed in.
        TOUCH
            .replace("(self, name)", "(self, name, suffix)")
            .replace("SUFFIX", "suffix"),
    ] {
        assert!(operations(&source).is_empty(), "{source}");
    }
}

#[test]
fn two_effects_in_a_row_are_not_joined() {
    // No private value is in use between lines 5 and 6, even though `path`
    // and `marker` appear on both sides.
    let source = "def refresh(self):
    path = self.first
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, path)
    path = self.second
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, path)
    return self.finish()
";
    assert!(!covers(source, 2, 9));
}

#[test]
fn a_check_or_log_line_on_a_private_value_belongs_to_the_result() {
    let source = |step: &str| {
        format!(
            "def load(package):
    path = join(package.root, NAME)
    {step}
    content = read(path)
    title = parse(content)['title']
    return format_heading(title)
"
        )
    };
    for step in [
        "if not exists(path):\n        raise Missing(NAME)",
        "LOGGER.debug('Reading %s', path)",
    ] {
        let text = source(step);
        let end = text.lines().count() - 1;
        let ops = operations(&text);
        let op = ops.iter().find(|op| (op.start, op.end) == (2, end));
        let op = op.unwrap_or_else(|| panic!("{text}\n{ops:?}"));
        assert_eq!(op.outputs, ["title"]);
        assert_eq!(op.hidden, ["content", "path"]);
    }
}

/// Get every range with `text` in it, from the checks that the planner shares.
fn splits(source: &str, text: &str) -> Vec<Split> {
    let settings = Settings {
        soft_limit: 0.0,
        ..Settings::default()
    };
    let scores = score_source(source, &settings).unwrap();
    let splits = scores.into_iter().flat_map(|score| score.splits);
    splits
        .filter(|split| source[split.range].contains(text))
        .collect()
}

fn scan(body: &str, end: &str) -> String {
    format!(
        "def scan(text, pos, words, path, error):
{body}
    names = set()
    for item in find_packages(path):
        if item.is_ready and item.name and item.size > 10:
            names.add(item.name.strip().lower().title())
    with open(path, 'w') as handler:
        for name in sorted(names):
            handler.write(name + 'line' + path)
    return {end}
"
    )
}

#[test]
fn an_object_is_shared_but_a_new_value_comes_back() {
    let source = scan(
        "    start = text.index('start of the word', pos)
    stop = text.index('end of the word', start)
    word = text[start:stop].strip().lower()
    words.append(word)
    pos += len(word) + stop - start
",
        "words, pos",
    );
    let found = splits(&source, "pos +=");
    assert_eq!(found.len(), 1, "{found:?}");
    let split = &found[0];
    assert!(source[split.range].contains("words.append"));
    assert_eq!(split.inputs, ["pos", "text", "words"]);
    assert_eq!(split.outputs, ["pos"]);
    assert_eq!(split.updated, ["pos", "words"]);
}

#[test]
fn a_new_value_cannot_get_lost_in_an_error() {
    let source = |handler: &str| {
        scan(
            &format!(
                "    try:
        start = text.index('start of the word', pos)
        stop = text.index('end of the word', start)
        pos += stop - start + len(text[start:stop].strip().lower())
        check_the_spelling_of_this_word(text[start:stop].strip().lower())
    except ValueError:
        {handler}
"
            ),
            "words, pos",
        )
    };
    // The handler reads the new value, which a helper that raises cannot give.
    let source_with_read = source("report_the_position(pos)\n        raise");
    for split in splits(&source_with_read, "pos +=") {
        let text = &source_with_read[split.range];
        assert!(
            !text.contains("check_the") || text.contains("report_the"),
            "{text}"
        );
    }
    // Here nobody can tell whether `pos` had its new value yet.
    let source = source("return SpellingError(text)");
    let found = splits(&source, "pos +=");
    assert!(
        found
            .iter()
            .any(|split| !source[split.range].contains("SpellingError")),
        "{found:?}"
    );
}

#[test]
fn a_name_that_loses_its_value_stays_where_it_is() {
    let body = |name: &str| {
        format!(
            "    try:
        words.extend(split_into_words(text, pos))
        words.remove(find_the_longest_word(words))
    except ValueError as {name}:
        report_that_there_are_no_words({name}, text, pos)
"
        )
    };
    // `error` has no value once the handler is over, so the original fails in
    // the last line. A helper would hide that and keep the old value.
    let source = scan(&body("error"), "words, error");
    assert!(splits(&source, "except ValueError").is_empty());
    let source = scan(&body("problem"), "words, error");
    assert_eq!(splits(&source, "except ValueError").len(), 1);
}

#[test]
fn leaving_early_does_not_hide_that_a_name_lost_its_value() {
    let source = scan(
        "    for word in split_into_words(text, pos):
        try:
            words.append(check_the_spelling_of_this_word(word))
        except ValueError as error:
            report_that_there_is_a_mistake(error, word, text)
            continue
",
        "words, error",
    );
    assert!(splits(&source, "except ValueError").is_empty());

    let source = scan(
        "    try:
        first_word = find_the_first_word(text, pos)
        del pos
        check_the_spelling_of_this_word(first_word, text)
    except ValueError:
        report_the_position(pos)
",
        "words",
    );
    for split in splits(&source, "del pos") {
        let text = &source[split.range];
        assert!(
            !text.contains("check_the") || text.contains("report_the"),
            "{text}"
        );
    }
}
