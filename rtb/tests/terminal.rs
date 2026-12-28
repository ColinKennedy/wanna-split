//! Building the final result can be a complete step after a fallible lookup.
use read_that_back::splits::planner::{analyze, render, Style};

const DISPLAY: &str = "class Catalog:
    def display(self, key, captions, prices):
        try:
            record = self.fetch(key)
        except Missing:
            return []
        if not record:
            warn(key)
            return []

        if self.wrap():
            trace(record.title)
            record = reflow(record)
        item = make_card(record.title)
        item['color'] = self.theme
        self.decorate(item)
        parts = [item]
        if captions and record.caption:
            trace('adding caption')
            self.add_caption(record, parts)
        if prices and record.price:
            self.add_price(record, parts)
        trace(repr(parts))
        return parts
";

#[test]
fn return_the_complete_builder_call_including_conditional_preparation_and_tracing() {
    let found = analyze(DISPLAY, 3).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}");
    };
    let [op] = finding.plans[0].as_slice() else {
        panic!("{finding:?}");
    };
    assert_eq!((op.start, op.end), (11, 24));
    assert_eq!(op.inputs, ["captions", "prices", "record", "self"]);
    assert_eq!(op.hidden, ["item", "parts"]);
    assert!(op.outputs.is_empty() && op.children.is_empty() && !op.checks);
    let json = serde_json::to_value(&found).unwrap();
    assert_eq!(json[0]["plans"][0][0]["returns"], "parts");
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        let text = render(&found, style);
        assert!(text.contains("return helper(...)"), "{text}");
        assert!(text.contains("return parts"), "{text}");
        assert!(!text.contains("call for side effects"), "{text}");
    }
}

const INVOICE: &str = "def invoice(code):
    product = lookup(code)
    if product is None:
        raise UnknownProduct(code)
    amount = product.quantity * product.price
    row = {'amount': amount}
    if product.tax:
        row['tax'] = amount * product.tax
    if product.discount:
        row['discount'] = amount * product.discount
    return row
";

#[test]
fn a_guarded_computation_can_build_a_mapping_without_a_receiver_or_rebinding() {
    let found = analyze(INVOICE, 1).unwrap();
    let [lookup, op] = found[0].plans[0].as_slice() else {
        panic!("{found:?}");
    };
    assert_eq!(lookup.outputs, ["product"]);
    assert!(serde_json::to_value(lookup)
        .unwrap()
        .get("returns")
        .is_none());
    assert_eq!((op.start, op.end), (5, 11), "{found:?}");
    assert_eq!(op.inputs, ["product"]);
    assert_eq!(op.hidden, ["amount", "row"]);
    assert_eq!(serde_json::to_value(op).unwrap()["returns"], "row");
}

#[test]
fn an_annotated_lookup_can_feed_conditional_updates_on_the_result_itself() {
    let source = DISPLAY
        .replace(
            "record = self.fetch(key)",
            "record: Record = self.fetch(key)",
        )
        .replace(
            "self.add_caption(record, parts)",
            "parts.append(record.caption)",
        )
        .replace(
            "self.add_price(record, parts)",
            "parts.append(record.price)",
        );
    let found = analyze(&source, 1).unwrap();
    let [finding] = found.as_slice() else {
        panic!("{found:?}");
    };
    let op = &finding.plans[0][0];
    assert_eq!(op.returns.as_deref(), Some("parts"));
    assert_eq!((op.start, op.end), (11, 24));
}

#[test]
fn the_extracted_caller_and_builder_need_no_more_splits() {
    let (caller, builder) = DISPLAY.split_once("\n\n").unwrap();
    let source = format!(
        "{caller}\n        return self._cards(record, captions, prices)\n\n    def _cards(self, record, captions, prices):\n{builder}"
    );
    let found = analyze(&source, 10).unwrap();
    assert!(found.is_empty(), "{found:?}");
}

fn no_direct_return(source: &str) {
    let found = analyze(source, 10).unwrap();
    for op in found.iter().flat_map(|f| f.plans.iter().flatten()) {
        assert!(op.returns.is_none(), "{op:?}\n{source}");
    }
}

#[test]
fn an_entry_guard_or_an_unrelated_decision_does_not_make_a_calling_workflow() {
    for source in [
        INVOICE.replace("code):\n    product = lookup(code)", "product):"),
        INVOICE.replace("lookup(code)", "code.product"),
        INVOICE.replace("product is None", "code is None"),
        INVOICE.replace(
            "    if product is None:\n        raise UnknownProduct(code)\n",
            "",
        ),
    ] {
        no_direct_return(&source);
    }
}

#[test]
fn a_direct_return_cannot_hide_unrelated_work_or_a_second_outcome() {
    for change in [
        DISPLAY.replace("record = reflow(record)", "record = other()"),
        DISPLAY.replace(
            "record = reflow(record)",
            "record = reflow(other := record)",
        ),
        DISPLAY.replace("self.decorate(item)", "self.flush_queue()"),
        DISPLAY.replace("parts = [item]", "parts = []"),
        DISPLAY.replace("parts = [item]", "parts = [item for item in self.items]"),
        DISPLAY.replace("self.add_price(record, parts)", "print(parts)"),
        DISPLAY.replace("self.add_price(record, parts)", "self.restock(record)"),
        DISPLAY.replace("trace(repr(parts))", "publish(record)"),
        DISPLAY.replace("self.add_price(record, parts)", "return []"),
        DISPLAY.replace("return parts", "return parts, record"),
        DISPLAY.replace("return parts", "return summarize(parts)"),
        DISPLAY.replace("return parts", "yield parts"),
        DISPLAY.replace("item['color']", "record['color']"),
        DISPLAY.replace(
            "record = self.fetch(key)",
            "record = self.fetch(key)\n            record = key",
        ),
        DISPLAY.replace(
            "record = self.fetch(key)",
            "if key:\n                record = self.fetch(key)",
        ),
    ] {
        no_direct_return(&change);
    }
}
