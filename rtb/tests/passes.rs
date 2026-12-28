//! Each pass keeps its position, iteration order and updates to shared data.
use read_that_back::splits::planner::{analyze, Operation};

fn pair(source: &str) -> [Operation; 2] {
    let mut findings = analyze(source, 1).unwrap();
    let plan = findings.remove(0).plans.remove(0);
    plan.try_into().unwrap()
}

fn no_passes(source: &str) {
    for finding in analyze(source, 3).unwrap() {
        for op in finding.plans.iter().flatten() {
            assert!(
                op.appends_to.is_none() && op.mutates.is_empty(),
                "{op:?}\n{source}"
            );
        }
    }
}

const TABLE: &str = "def merge(grid, source, config):
    keys, rows = align([entry.code for entry in source])
    grid.columns = slots = []
    for key in keys:
        column = Column()
        column.key = key
        column.data = config.default or None
        slots.append(column)
    grid.width = len(grid.columns)

    for i, row in enumerate(rows):
        for j, key in enumerate(keys):
            entry = Column()
            entry.key = key
            if row[j] is None:
                lookup = config.find(i, grid.previous, key)
            else:
                lookup = row[j]
            entry.data = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)
";

#[test]
fn publish_the_list_before_populating_it_then_rewrite_the_aligned_rows() {
    let [first, second] = pair(TABLE);
    assert_eq!((first.start, first.end), (4, 8));
    assert_eq!(first.inputs, ["config", "keys", "slots"]);
    assert_eq!(first.appends_to.as_deref(), Some("slots"));
    assert_eq!((second.start, second.end), (11, 20));
    assert_eq!(second.inputs, ["config", "grid", "keys", "rows"]);
    assert_eq!(second.mutates, ["rows"]);
    assert!(first.outputs.is_empty() && second.outputs.is_empty());
}

#[test]
fn both_layouts_and_the_exact_index_must_agree() {
    for source in [
        TABLE.replace("entry = Column()", "entry = Header()"),
        TABLE.replace("entry.data =", "entry.extra ="),
        TABLE.replace("entry.key = key", "entry.key = i"),
        TABLE.replace("len(grid.columns)", "len(grid.other)"),
        TABLE.replace("row[j] = entry", "row[i] = entry"),
        TABLE
            .replace("if row[j]", "if other[j]")
            .replace("lookup = row[j]", "lookup = other[j]"),
        TABLE.replace("entry.key =", "row = scratch\n            entry.key ="),
        TABLE.replace("column.key = key", "column.key = (saved := key)"),
        TABLE.replace("del grid.previous", "send(entry)\n    del grid.previous"),
        format!("enumerate = custom\n{TABLE}"),
    ] {
        no_passes(&source);
    }
}

#[test]
fn the_record_must_still_depend_on_the_aligned_row() {
    for source in [
        TABLE.replace("entry.data =", "lookup = cached\n            entry.data ="),
        TABLE.replace(
            "lookup = row[j]",
            "lookup = row[j]\n                lookup = cached",
        ),
        TABLE.replace("column.key = key", "key = cached\n        column.key = key"),
        TABLE.replace(
            "entry.key = key",
            "i = offset(i)\n            entry.key = key",
        ),
    ] {
        no_passes(&source);
    }
}

const PACKET: &str = "def encode(properties, streams):
    fields = []
    for key, values in properties:
        if single(values):
            values = [values]
        for part in values:
            if part is not None:
                if needs_encoding(part):
                    part = format_value(part)
                fields.append((key, part))

    for label, part in streams:
        encoding = None
        if isinstance(part, tuple):
            handle, encoding = part
        else:
            handle = part
        if handle is None:
            continue
        data = handle.read()
        block = Block(label, data)
        block.prepare(encoding)
        fields.append(block)
    payload, media = serialize(fields)
    return payload, media
";

#[test]
fn transform_two_sources_into_the_same_ordered_list() {
    let [first, second] = pair(PACKET);
    assert_eq!((first.start, first.end), (3, 10));
    assert_eq!((second.start, second.end), (12, 23));
    assert_eq!(first.inputs, ["fields", "properties"]);
    assert_eq!(second.inputs, ["fields", "streams"]);
    for op in [first, second] {
        assert_eq!(op.appends_to.as_deref(), Some("fields"));
        assert!(op.outputs.is_empty() && op.mutates.is_empty());
        assert!(!op.hidden.iter().any(|n| n == "part"));
    }
}

#[test]
fn a_second_sink_an_independent_action_or_a_live_loop_result_rules_out_the_pair() {
    for source in [
        PACKET.replace("fields.append(block)", "extra.append(block)"),
        PACKET.replace("fields = []", "fields = []\n    import sink as fields"),
        PACKET.replace("serialize(fields)", "serialize(other)"),
        PACKET.replace(
            "data = handle.read()",
            "log(label)\n        data = handle.read()",
        ),
        PACKET.replace("block.prepare(encoding)", "handle.prepare(encoding)"),
        PACKET.replace("handle.read()", "handle.pop()"),
        PACKET.replace("continue", "return None"),
        PACKET.replace("label, part in streams", "label, part in properties"),
        PACKET.replace("part = format_value(part)", "streams = format_value(part)"),
        PACKET.replace("serialize(fields)", "serialize(fields, label)"),
        PACKET.replace("if single(values):", "if (flag := single(values)):"),
    ] {
        no_passes(&source);
    }
}

#[test]
fn a_later_store_cannot_hide_an_independent_read() {
    for source in [
        PACKET.replace(
            "data = handle.read()",
            "data = next(streams)\n        data = handle.read()",
        ),
        PACKET.replace(
            "encoding = None",
            "encoding = next(streams)\n        encoding = None",
        ),
        PACKET.replace(
            "for part in values:",
            "part = next(values)\n        for part in values:",
        ),
        PACKET.replace(
            "handle = part",
            "handle = part\n            encoding = None",
        ),
        PACKET.replace("handle = part", "continue"),
    ] {
        no_passes(&source);
    }
}

const INDEX: &str = "def build(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (action := policy(row)) != 'save':
            if action == 'merge':
                row.clear()
                row.update(self.resolve(k, sources, kept))
            elif action == 'restore':
                saved = row.pop('extra')
                row.clear()
                row.update(self.resolve(k, sources, kept))
                row['extra'] = saved
        else:
            lookup[k] = self.resolve(k, sources, kept)

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered
";

#[test]
fn disclose_updates_through_both_fields_and_return_the_index_for_the_second_pass() {
    let [first, second] = pair(INDEX);
    assert_eq!((first.start, first.end), (2, 15));
    assert_eq!((second.start, second.end), (17, 23));
    assert_eq!(first.inputs, ["gathered", "self", "sources"]);
    assert_eq!(second.inputs, ["gathered", "lookup"]);
    assert_eq!(first.mutates, ["gathered"]);
    assert_eq!(second.mutates, ["gathered"]);
    assert_eq!(first.outputs, ["lookup"]);
    assert!(first.hidden.iter().any(|n| n == "action"));
    assert!(second.outputs.is_empty());
}

#[test]
fn the_filter_update_restore_and_deferred_application_must_remain_connected() {
    for source in [
        INDEX.replacen("gathered['candidates']", "gathered['other']", 1),
        INDEX.replace("action :=", "row :="),
        INDEX.replace("action :=", "sources :="),
        INDEX.replace("row['extra'] = saved", "row['other'] = saved"),
        INDEX.replace("lookup[k] = self.resolve", "lookup[k] = self.other"),
        INDEX.replace("gathered['waiting']", "other['waiting']"),
        INDEX.replace("item.copy(), flag, lookup", "item.copy(), flag, sources"),
        INDEX.replace(
            "item.copy(), flag, lookup",
            "item.copy(), (other := flag), lookup",
        ),
        INDEX.replace("item.update(result)", "other.update(result)"),
        INDEX.replace("attach(lookup)", "attach(action)"),
        INDEX.replace("item.clear()", "del flag\n        item.clear()"),
    ] {
        no_passes(&source);
    }
}

#[test]
fn preserve_the_index_and_the_live_inputs_to_each_replacement() {
    let preserve_extra = |name: &str| {
        INDEX.replace(
            "item.clear()\n        item.update(result)",
            &format!(
                "{name} = item.pop('extra')
        item.clear()
        item.update(result)
        item['extra'] = {name}"
            ),
        )
    };
    for source in [
        INDEX.replace("saved", "kept"),
        INDEX.replace("saved", "lookup"),
        INDEX.replace("action", "lookup"),
        INDEX.replace("action", "kept"),
        INDEX.replace("row", "kept"),
        preserve_extra("result"),
    ] {
        no_passes(&source);
    }

    let [first, second] = pair(&preserve_extra("extra"));
    assert_eq!(first.outputs, ["lookup"]);
    assert!(second.hidden.iter().any(|name| name == "extra"));
}
