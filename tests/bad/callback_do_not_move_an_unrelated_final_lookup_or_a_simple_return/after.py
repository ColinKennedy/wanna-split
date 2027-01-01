"""Do not move an unrelated final lookup or a simple return.

A callback may leave its factory only when its captures stay bound.

``Was`` compares with ``collect`` in
bad/callback_the_adapter_is_selected_before_the_loop_and_styling_is_optional_after_it.
"""


# Was: results = [decorate(value, theme) for value in results]
# Now: results = [decorate(value, theme) for value in rows]
def collect(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_15_19(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in rows]
    return results


# WS212
def _lines_15_19(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# Was: theme = self.load(self.label)
# Now: theme = load(rows)
def collect_2(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_35_39(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = load(rows)
        results = [decorate(value, theme) for value in results]
    return results


# WS212
def _lines_35_39(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# Was: theme = self.load(self.label)
# Now: theme = self.pop(self.label)
def collect_3(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_55_59(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.pop(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# WS212
def _lines_55_59(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# Was: if self.label:
# Now: if self.labels.pop():
def collect_4(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_75_79(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.labels.pop():
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# WS212
def _lines_75_79(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# Was: results = [decorate(value, theme) for value in results]
# Now: results = [decorate(value, theme, self.labels.pop()) for value in results]
def collect_5(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_95_99(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme, self.labels.pop()) for value in results]
    return results


# WS212
def _lines_95_99(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# Was: results = [decorate(value, theme) for value in results]
# Now: results = [decorate(value, mode) for value in results]
def collect_6(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_115_119(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, mode) for value in results]
    return results


# WS212
def _lines_115_119(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# Was: return results
# Now: return rows
def collect_7(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_135_139(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return rows


# WS212
def _lines_135_139(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send


# Was: results = [decorate(value, theme) for value in results]
# Now: results = [decorate(value, theme) for value in results if valid(value)]
def collect_8(self, rows, mode):
    results = []
    emit = results.append
    send = _lines_155_159(emit, mode)
    def save(item):
        send(item)
    for row in rows:
        save(row)
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results if valid(value)]
    return results


# WS212
def _lines_155_159(emit, mode):
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    return send
