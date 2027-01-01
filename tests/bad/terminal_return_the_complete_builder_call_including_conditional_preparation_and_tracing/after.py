"""Return the complete builder call including conditional preparation and tracing.

Building the final result can be a complete step after a fallible lookup.
"""


class Catalog:
    def display(self, key, captions, prices):
        try:
            record = self.fetch(key)
        except Missing:
            return []
        if not record:
            warn(key)
            return []

        return _lines_17_30(captions, prices, record, self)


# WS205
def _lines_17_30(captions, prices, record, self):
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
