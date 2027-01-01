"""The adapter is selected before the loop and styling is optional after it.

A callback may leave its factory only when its captures stay bound.
"""


def collect(self, rows, mode):
    results = _lines_8_18(mode, rows)
    return _lines_19_22(results, self)


# WS212
def _lines_10_14(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# WS212
def _lines_8_18(mode, rows):
    results = []
    emit = results.append
    send = _lines_10_14(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return results


# WS205
def _lines_19_22(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results
