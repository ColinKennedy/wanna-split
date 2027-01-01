//! Building the final result can be a complete step after a fallible lookup.
use wanna_split::splits::planner::{analyze, render, Style};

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
