"""Do not move an unrelated final lookup or a simple return.

A callback may leave its factory only when its captures stay bound.

``Was`` compares with ``collect`` in
bad/callback_the_adapter_is_selected_before_the_loop_and_styling_is_optional_after_it.
"""


# Was: results = [decorate(value, theme) for value in results]
# Now: results = [decorate(value, theme, self.labels.pop()) for value in results]
def collect(self, rows, mode):
    results = _lines_13_23(mode, rows)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme, self.labels.pop()) for value in results]
    return results


# WS212
def _lines_15_19(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# WS212
def _lines_13_23(mode, rows):
    results = []
    emit = results.append
    send = _lines_15_19(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return results
