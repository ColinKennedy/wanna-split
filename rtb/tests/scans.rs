//! Complete scans can hide local decisions while leaving the caller's next step visible.
use read_that_back::splits::planner::{analyze, render, Style};

const MODES: &str = "def start(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
        basic = True
        for feature in ['zoom', 'pan']:
            if not supports(camera, feature):
                basic = False
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)
";

#[test]
fn keep_both_complete_feature_scans_together_before_the_ordered_choice() {
    for source in [
        MODES.to_owned(),
        MODES.replace("['zoom', 'pan']", "('zoom', 'pan')"),
        MODES
            .replace("True", "initial")
            .replace("False", "True")
            .replace("initial", "False")
            .replace("not supports", "supports"),
    ] {
        let found = analyze(&source, 10).unwrap();
        let [plan] = found[0].plans.as_slice() else {
            panic!("{found:?}")
        };
        let [op] = plan.as_slice() else {
            panic!("{plan:?}")
        };
        assert_eq!((op.start, op.end), (5, 12));
        assert_eq!(op.inputs, ["camera"]);
        assert_eq!(op.outputs, ["wide", "basic"]);
        assert_eq!(op.hidden, ["feature"]);
        assert!(!op.checks && op.mutates.is_empty() && op.children.is_empty());
        assert!(op.complete_scans);
        assert!(
            render(&found, Style::Review).contains("Evaluate every test, including repeated ones")
        );
    }
}

#[test]
fn independent_tests_or_visible_iteration_state_do_not_justify_a_pair() {
    for source in [
        MODES.replacen("supports(camera, feature)", "expects(camera, feature)", 1),
        MODES.replacen("supports(camera, feature)", "supports(live, feature)", 1),
        MODES.replace("['zoom', 'pan']", "required(camera)"),
        MODES.replace("['zoom', 'pan']", "['zoom', 'tilt', 'pan']"),
        MODES.replace("basic = False", "basic = True"),
        MODES.replace("wide = False", "wide = False\n                break"),
        MODES.replace(
            "wide = False",
            "wide = False\n                camera.reset()",
        ),
        MODES.replace("elif basic:", "elif available and basic:"),
        MODES.replace("enable(camera, live)", "enable(camera, live, feature)"),
        MODES.replace("wide = True", "wide = True; log(camera)"),
        MODES.replace("for camera in cameras:", "camera = cameras[0]\n    try:")
            + "    except OSError:\n        warn(wide)\n",
    ] {
        let found = analyze(&source, 10).unwrap();
        assert!(
            found
                .iter()
                .flat_map(|f| f.plans.iter().flatten())
                .all(|op| op.outputs.len() != 2),
            "{source}\n{found:?}"
        );
    }
}

const ORDERED: &str = "def show(self, stream, album, colors, requested):
    stream.title(album.title)
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.tracks
        tracks = sorted(tracks, key=lambda track: track.title)
    marker = '-'
    count = len(tracks)
    for i, song in enumerate(tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + song.name
        self.write(stream, caption)
        self.preview(stream, song, colors)
";

#[test]
fn the_heading_stays_in_the_caller_when_the_selected_rows_have_their_own_display() {
    let found = analyze(ORDERED, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (3, 15));
    assert_eq!(
        op.inputs,
        ["album", "colors", "requested", "self", "stream"]
    );
    assert_eq!(
        op.hidden,
        ["caption", "count", "i", "marker", "song", "tracks"]
    );
    assert!(op.outputs.is_empty() && !op.returns_branch);
    let smaller = ORDERED.replace(", colors", "");
    assert_eq!(analyze(&smaller, 1).unwrap()[0].plans[0][0].start, 3);
}

#[test]
fn a_sort_key_must_be_local_and_the_whole_loop_must_consume_the_selection() {
    for source in [
        format!("sorted = remember\n{ORDERED}"),
        ORDERED.replace("requested):", "requested, sorted):"),
        ORDERED.replace("track.title", "requested.title"),
        ORDERED.replace("lambda track:", "lambda track=other:"),
        ORDERED.replace("track.title", "track.title()"),
        ORDERED.replace("tracks = album.tracks", "tracks = album.all"),
        ORDERED.replace("enumerate(tracks", "enumerate(album.tracks"),
        ORDERED.replace("self.preview", "another.preview"),
        ORDERED.replace("marker + song.name", "colors.pop()"),
        ORDERED
            .replace("for i, song", "for i, album.current")
            .replace("song.name", "album.current.name")
            .replace(
                "stream, song, colors",
                "stream, marker, album.current, colors",
            ),
        ORDERED.replace("stream, song, colors", "stream, marker, colors"),
    ] {
        assert!(
            analyze(&source, 3)
                .unwrap()
                .iter()
                .flat_map(|f| &f.plans)
                .flatten()
                .all(|op| op.start != 3),
            "{source}"
        );
    }
}

const LOOKUP: &str = "def post(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member)
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)
";

#[test]
fn a_search_must_find_an_item_or_raise_before_producing_the_value() {
    let findings = analyze(LOOKUP, 1).unwrap();
    let op = &findings[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 7));
    assert_eq!(op.inputs, ["identifier", "team"]);
    assert_eq!(op.outputs, ["mailbox"]);
    assert_eq!(op.hidden, ["member"]);
    for source in [
        LOOKUP.replace("address(team, member)", "address(team, identifier)"),
        LOOKUP.replace("address(team, member)", "team.pop(member)"),
        LOOKUP.replace(
            "address(team, member)",
            "address(team, member, 'events' in dir())",
        ),
        LOOKUP.replace("== identifier:", "== identifier.pop():"),
        LOOKUP.replace("raise LookupError(identifier)", "pass"),
        LOOKUP.replace("notify(mailbox, urgent)", "notify(mailbox, urgent, member)"),
        LOOKUP.replace("events.pending()", "(fetch(k) for k in events)"),
        LOOKUP.replace("== 5", "== identifier"),
        format!("any = save_iterator\n{LOOKUP}"),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

const RECORDS: &str = "def index(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(candidate)
";

#[test]
fn compare_derived_collections_for_one_pair_without_moving_the_append() {
    let found = analyze(RECORDS, 1).unwrap();
    let check = &found[0].plans[0][0];
    assert_eq!((check.start, check.end), (4, 8));
    assert_eq!(check.inputs, ["at", "candidate", "db"]);
    assert!(check.checks && check.outputs.is_empty());
    assert_eq!(check.hidden, ["prior"]);
    for source in [
        RECORDS.replace("candidate.tags", "at.tags"),
        RECORDS.replace("candidate.tags", "candidate.tags.pop()"),
        RECORDS.replace("Conflict(at)", "Conflict(at.pop())"),
        RECORDS
            .replace("candidate.tags}", "db.tags if at}")
            .replace("candidate.keys}", "candidate.keys if at}"),
        RECORDS.replace("{v.id for v in prior.tags}", "prior.tags"),
        RECORDS.replace("raise Conflict(at)", "continue"),
        RECORDS.replace("append(candidate)", "append(prior)"),
    ] {
        assert!(analyze(&source, 3).unwrap().is_empty(), "{source}");
    }
}

const TOTAL: &str = "def inspect(self, data, count):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum(a.price * b.price for a, b in zip(values, values[1:] + values[:1]))
    self.cost = total / 4
    self.average = sum(v.price * v.amount for v in data) / count
    update(self)
";

#[test]
fn finish_the_reduction_in_the_helper_and_publish_its_value_in_the_caller() {
    let found = analyze(TOTAL, 1).unwrap();
    let op = &found[0].plans[0][0];
    assert_eq!((op.start, op.end), (2, 7));
    assert_eq!(op.inputs, ["count", "data", "self"]);
    assert!(op.outputs.is_empty() && op.mutates.is_empty());
    let assignment = op.assignment.as_ref().unwrap();
    assert_eq!(assignment.target, "self.cost");
    assert_eq!(assignment.value, "total / 4");
    assert!(op.hidden.contains(&"total".into()));
    assert!(render(&found, Style::Review).contains("return total / 4"));
    let wrapped = TOTAL.replace("total / 4", "(total\n        / 4)");
    let found = analyze(&wrapped, 1).unwrap();
    let assignment = found[0].plans[0][0].assignment.as_ref().unwrap();
    let function = format!("def calculate():\n    return {}\n", assignment.value);
    assert!(
        ruff_python_parser::parse_module(&function).is_ok(),
        "{function}"
    );
}

#[test]
fn do_not_hide_a_reused_sum_or_move_a_second_calculation() {
    for source in [
        TOTAL.replace("update(self)", "update(self, total)"),
        TOTAL.replace("total / 4", "total / factor()"),
        TOTAL.replace("data[lo:hi]", "data.pop(lo)"),
        TOTAL.replace("values[1:]", "values[index():]"),
        TOTAL.replace("a.price", "other.price"),
        TOTAL.replace("a.price", "a.calculate()"),
        format!("zip = local_pairing\n{TOTAL}"),
        format!("sum = collect\n{TOTAL}"),
    ] {
        assert!(
            analyze(&source, 3)
                .unwrap()
                .iter()
                .flat_map(|f| &f.plans)
                .flatten()
                .all(|op| op.assignment.is_none()),
            "{source}"
        );
    }
}
