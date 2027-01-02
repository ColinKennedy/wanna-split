"""The adapter is selected before the loop and styling is optional after it.

A callback may leave its factory only when its captures stay bound.
"""


def collect(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results
