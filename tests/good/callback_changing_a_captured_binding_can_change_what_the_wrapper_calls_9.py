"""Changing a captured binding can change what the wrapper calls.

A callback may leave its factory only when its captures stay bound.

``Was`` compares with ``collect`` in
bad/callback_the_adapter_is_selected_before_the_loop_and_styling_is_optional_after_it.
"""


# Now: nonlocal mode
# Now: mode = next_mode()
def collect(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        nonlocal mode
        mode = next_mode()
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results
