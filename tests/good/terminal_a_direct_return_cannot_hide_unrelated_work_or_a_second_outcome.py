"""A direct return cannot hide unrelated work or a second outcome.

Building the final result can be a complete step after a fallible lookup.

``Was`` compares with ``Catalog`` in
bad/terminal_return_the_complete_builder_call_including_conditional_preparation_and_tracing.
"""


# Was: record = reflow(record)
# Now: record = other()
class Catalog:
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
            record = other()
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


# Was: record = reflow(record)
# Now: record = reflow(other := record)
class Catalog_2:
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
            record = reflow(other := record)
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


# Was: self.decorate(item)
# Now: self.flush_queue()
class Catalog_3:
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
        self.flush_queue()
        parts = [item]
        if captions and record.caption:
            trace('adding caption')
            self.add_caption(record, parts)
        if prices and record.price:
            self.add_price(record, parts)
        trace(repr(parts))
        return parts


# Was: parts = [item]
# Now: parts = []
class Catalog_4:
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
        parts = []
        if captions and record.caption:
            trace('adding caption')
            self.add_caption(record, parts)
        if prices and record.price:
            self.add_price(record, parts)
        trace(repr(parts))
        return parts


# Was: parts = [item]
# Now: parts = [item for item in self.items]
class Catalog_5:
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
        parts = [item for item in self.items]
        if captions and record.caption:
            trace('adding caption')
            self.add_caption(record, parts)
        if prices and record.price:
            self.add_price(record, parts)
        trace(repr(parts))
        return parts


# Was: self.add_price(record, parts)
# Now: print(parts)
class Catalog_6:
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
            print(parts)
        trace(repr(parts))
        return parts


# Was: self.add_price(record, parts)
# Now: self.restock(record)
class Catalog_7:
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
            self.restock(record)
        trace(repr(parts))
        return parts


# Was: trace(repr(parts))
# Now: publish(record)
class Catalog_8:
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
        publish(record)
        return parts


# Was: self.add_price(record, parts)
# Now: return []
class Catalog_9:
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
            return []
        trace(repr(parts))
        return parts


# Was: return parts
# Now: return parts, record
class Catalog_10:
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
        return parts, record


# Was: return parts
# Now: return summarize(parts)
class Catalog_11:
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
        return summarize(parts)


# Was: return parts
# Now: yield parts
class Catalog_12:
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
        yield parts


# Was: item['color'] = self.theme
# Now: record['color'] = self.theme
class Catalog_13:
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
        record['color'] = self.theme
        self.decorate(item)
        parts = [item]
        if captions and record.caption:
            trace('adding caption')
            self.add_caption(record, parts)
        if prices and record.price:
            self.add_price(record, parts)
        trace(repr(parts))
        return parts


# Now: record = key
class Catalog_14:
    def display(self, key, captions, prices):
        try:
            record = self.fetch(key)
            record = key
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


# Was: record = self.fetch(key)
# Now: if key:
# Now: record = self.fetch(key)
class Catalog_15:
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
