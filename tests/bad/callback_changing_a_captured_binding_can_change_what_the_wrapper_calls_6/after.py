"""Changing a captured binding can change what the wrapper calls.

A callback may leave its factory only when its captures stay bound.

``Was`` compares with ``collect`` in
bad/callback_the_adapter_is_selected_before_the_loop_and_styling_is_optional_after_it.
"""


# Was: if mode in ("wide", "narrow"):
# Now: if mode.history.pop() in ("wide", "narrow"):
def collect(self, rows, mode):
    results = _lines_13_23(mode, rows)
    return _lines_24_27(results, self)


# WS212
def _lines_13_23(mode, rows):
    results = []
    emit = results.append
    send = emit
    if mode.history.pop() in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return results


# WS205
def _lines_24_27(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results
