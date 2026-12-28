//! Related products earn a shared boundary through their data dependencies.
use read_that_back::splits::planner::{analyze, render, Operation, Style};

fn plan(source: &str) -> Vec<Operation> {
    let findings = analyze(source, 1).unwrap();
    let [finding] = findings.as_slice() else {
        panic!("{source}\n{findings:?}")
    };
    finding.plans[0].clone()
}

fn reject(source: &str, unwanted: impl Fn(&Operation) -> bool) {
    for finding in analyze(source, 10).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(!unwanted(op), "{op:?}\n{source}");
        }
    }
}

const RANK: &str = "def rank(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None
";

#[test]
fn eager_ordering_inside_the_traversal_keeps_both_tables() {
    let op = &plan(RANK)[0];
    assert_eq!((op.start, op.end), (3, 9));
    assert_eq!(op.inputs, ["records"]);
    assert_eq!(op.outputs, ["order", "ranks"]);
    for changed in [
        format!("from tools import defer as sorted\n{RANK}"),
        RANK.replace("source, key", "source, key, sorted"),
        RANK.replace("sorted(", "schedule("),
        RANK.replace("ranks[item]", "(previous := ranks[item])"),
        RANK.replace("ranks[item]", "records.pop(item)"),
        RANK.replace("len(positions)", "len(positions) + records.pop()"),
        RANK.replace("ranks[item]", "(rank for rank in records)"),
        RANK.replace("order = {}", "order = records.existing"),
        RANK.replace(
            "order[group] =",
            "ledger[group] = scores\n        order[group] =",
        ),
        RANK.replace(
            "order[group] =",
            "group.append(scores)\n        order[group] =",
        ),
        RANK.replace("reverse=True", "reverse=records.pop()"),
    ] {
        reject(&changed, |op| op.outputs.len() == 2);
    }
}

const CATALOG: &str = "def catalog(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    heading = normalize(title)
    return heading + text, by_key
";

#[test]
fn two_passes_share_the_same_private_series() {
    for source in [
        CATALOG.to_owned(),
        CATALOG
            .replace("tuple((", "[(")
            .replace("active)", "active]"),
    ] {
        let op = &plan(&source)[0];
        assert_eq!((op.start, op.end), (2, 9));
        assert_eq!(op.inputs, ["records"]);
        assert_eq!(op.outputs, ["text", "by_key"]);
    }
    for changed in [
        CATALOG.replace("tuple((", "later(("),
        CATALOG.replace("records, title", "records, title, tuple"),
        CATALOG.replace("in pairs:", "in records:"),
        CATALOG.replace("for k, v in pairs}", "for k, v in records}"),
        CATALOG.replace("{k: v", "{DEFAULT: v"),
        CATALOG.replace("{k: v", "{k: records.pop()"),
        CATALOG.replace("= DEFAULT", "= records.pop()"),
        CATALOG.replace("render_line(k, v)", "render_line(records.pop())"),
        CATALOG.replace("parts.append(line)", "parts.append(DEFAULT)"),
        CATALOG.replace("join(parts)", "join(records)"),
        CATALOG.replace(
            "heading = normalize(title)",
            "pairs = read(title)\n    heading = normalize(pairs)",
        ),
    ] {
        reject(&changed, |op| op.outputs.len() == 2);
    }
}

const PARCELS: &str = "def parcels(stock, vip, guest, team):
    try:
        vip = {vip} if vip in stock else vip
        guest = {guest} if guest in stock else guest
        team = {team} if team in stock else team
        overlap = vip & guest & team
        if overlap:
            raise Conflict(overlap)
        combined = vip | guest | team
        if combined - stock:
            raise Missing(combined)
    except TypeError:
        raise Invalid()
    if not available(stock):
        raise Closed()
    for entry in stock:
        allocate(entry, vip, guest, team)
";

#[test]
fn replace_related_arguments_only_after_all_the_checks_succeed() {
    let op = &plan(PARCELS)[0];
    assert_eq!((op.start, op.end), (2, 15));
    assert_eq!(op.outputs, ["vip", "guest", "team"]);
    assert_eq!(op.hidden, ["combined", "overlap"]);
    assert!(op.mutates.is_empty());
    let review = render(&analyze(PARCELS, 1).unwrap(), Style::Review);
    assert!(review.contains("normalized values"));
    assert!(!review.contains("one traversal"));
    let pair = PARCELS
        .replace("        team = {team} if team in stock else team\n", "")
        .replace(", team", "")
        .replace(" & team", "")
        .replace(" | team", "");
    assert_eq!(plan(&pair)[0].outputs, ["vip", "guest"]);
    for changed in [
        PARCELS.replace("{guest}", "{vip}"),
        PARCELS.replace("guest in stock", "guest in team"),
        PARCELS.replace("vip & guest & team", "vip & guest"),
        PARCELS.replace("raise Invalid()", "pass"),
        PARCELS.replace("available(stock)", "available(stock.pop())"),
        PARCELS.replace("available(stock)", "available(vip)"),
    ] {
        reject(&changed, |op| op.outputs.len() == 3);
    }
}

const DIVIDE: &str = "def divide(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)
";

#[test]
fn partition_preserves_original_object_edits_and_the_later_capture() {
    let op = &plan(DIVIDE)[0];
    assert_eq!((op.start, op.end), (2, 16));
    assert_eq!(op.inputs, ["defaults", "records"]);
    assert_eq!(op.mutates, ["records"]);
    assert_eq!(op.outputs, ["rest", "chosen"]);
    let alias = format!(
        "def divide(records, defaults):\n    rest = records\n    cold = {}",
        DIVIDE.split_once("cold = ").unwrap().1
    );
    assert_eq!(plan(&alias)[0].mutates, ["records"]);
    for changed in [
        DIVIDE.replace("rest = records", "rest = defaults"),
        DIVIDE.replace("rest.pop('cold'", "records.pop('cold'"),
        DIVIDE.replace("valid(records)", "valid(records.pop())"),
        DIVIDE.replace("update(defaults)", "update(defaults.pop())"),
        DIVIDE.replace("['hot']", "['cold']"),
        DIVIDE.replace("= cold\n", "= hot\n"),
        DIVIDE.replace("target.apply(chosen)", "target.apply(cold)"),
        DIVIDE.replace("lambda target:", "lambda target=choose():"),
        DIVIDE.replace("batch = make", "audit(chosen)\n    batch = make"),
        DIVIDE.replace("run(batch)", "run(batch, lambda out: out.save(rest))"),
    ] {
        reject(&changed, |op| op.outputs.len() == 2);
    }
}

const ROUTE: &str = "def route(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt
";

#[test]
fn keep_the_pair_walk_and_the_complete_acquisition_separate() {
    let ops = plan(ROUTE);
    let [walk, write] = ops.as_slice() else {
        panic!("{ops:?}")
    };
    assert_eq!((walk.start, walk.end), (4, 9));
    assert_eq!(walk.inputs, ["token"]);
    assert_eq!(walk.outputs, ["parent", "parts"]);
    assert_eq!((write.start, write.end), (15, 21));
    assert_eq!(write.inputs, ["store", "parts"]);
    assert_eq!(write.returns.as_deref(), Some("receipt"));
    for changed in [
        ROUTE.replace("peel(parent)", "other(parent)"),
        ROUTE.replace("if not part:", "if not parts:"),
        ROUTE.replace("combine(part, parts)", "combine(part, parent)"),
        ROUTE.replace("unknown(parent)", "unknown(parent.pop())"),
    ] {
        reject(&changed, |op| op.outputs.len() == 2);
    }
    for changed in [
        ROUTE.replace("options=opts", "options=parts"),
        ROUTE.replace("store.read(parts)", "parts"),
        ROUTE.replace("store.read(parts)", "store.pop(parts)"),
        ROUTE.replace("release(handle)", "release(receipt)"),
        ROUTE.replace("finally:", "except Failure:"),
    ] {
        reject(&changed, |op| op.returns.is_some());
    }
}
