"""Changing a captured binding can change what the wrapper calls.

A callback may leave its factory only when its captures stay bound.

``Was`` compares with ``collect`` in
bad/callback_the_adapter_is_selected_before_the_loop_and_styling_is_optional_after_it.
"""


# Now: mode = read_mode()
def collect(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    mode = read_mode()
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_24_27(results, self)


# WS205
def _lines_24_27(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Now: emit = record
def collect_2(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    emit = record
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_44_47(results, self)


# WS205
def _lines_44_47(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Was: def wrap(value: Item) -> None:
# Now: def wrap(value: Item = get()) -> None:
def collect_3(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item = get()) -> None:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_64_67(results, self)


# WS205
def _lines_64_67(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Now: @track
def collect_4(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        @track
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_84_87(results, self)


# WS205
def _lines_84_87(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Was: emit(decorate(value, mode))
# Now: emit(decorate(value, rows))
def collect_5(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, rows))
        send = wrap
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_104_107(results, self)


# WS205
def _lines_104_107(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Was: if mode in ("wide", "narrow"):
# Now: if mode.history.pop() in ("wide", "narrow"):
def collect_6(self, rows, mode):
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
    return _lines_124_127(results, self)


# WS205
def _lines_124_127(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Was: send(item)
# Now: wrap(item)
def collect_7(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    def save(item):
        wrap(item)
    for row in rows:
        save(row)
    return _lines_144_147(results, self)


# WS205
def _lines_144_147(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results


# Now: del mode
def collect_8(self, rows, mode):
    results = []
    emit = results.append
    send = emit
    if mode in ("wide", "narrow"):
        def wrap(value: Item) -> None:
            emit(decorate(value, mode))
        send = wrap
    del mode
    def save(item):
        send(item)
    for row in rows:
        save(row)
    return _lines_164_167(results, self)


# WS205
def _lines_164_167(results, self):
    if self.label:
        theme = self.load(self.label)
        results = [decorate(value, theme) for value in results]
    return results
