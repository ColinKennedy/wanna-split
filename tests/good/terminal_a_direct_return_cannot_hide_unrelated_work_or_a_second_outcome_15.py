"""A direct return cannot hide unrelated work or a second outcome.

Building the final result can be a complete step after a fallible lookup.

``Was`` compares with ``Catalog`` in
bad/terminal_return_the_complete_builder_call_including_conditional_preparation_and_tracing.
"""


# Was: record = self.fetch(key)
# Now: if key:
# Now: record = self.fetch(key)
class Catalog:
    def display(self, key, captions, prices):
        try:
            if key:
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
