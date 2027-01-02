"""An annotated lookup can feed conditional updates on the result itself.

Building the final result can be a complete step after a fallible lookup.
"""


class Catalog:
    def display(self, key, captions, prices):
        try:
            record: Record = self.fetch(key)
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
        parts.append(record.caption)
    if prices and record.price:
        parts.append(record.price)
    trace(repr(parts))
    return parts
