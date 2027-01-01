"""A bare local annotation cannot become a global lookup in the factory.

A callback may leave its factory only when its captures stay bound.

``Was`` compares with ``collect`` in
bad/callback_the_adapter_is_selected_before_the_loop_and_styling_is_optional_after_it.
"""


# Was: def wrap(value: Item) -> None:
# Now: Item: type
# Now: def wrap(value: Item) -> Result:
def collect(self, rows, mode):
    Item: type
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> Result:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_26_29(results, self)


# WS205
def _lines_26_29(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Was: def wrap(value: Item) -> None:
# Now: Result: type
# Now: def wrap(value: Item) -> Result:
def collect_2(self, rows, mode):
    Result: type
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> Result:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_48_51(results, self)


# WS205
def _lines_48_51(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results
