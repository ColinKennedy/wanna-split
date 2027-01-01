"""Finish the reduction in the helper and publish its value in the caller.

Complete scans can hide local decisions while leaving the caller's next step
visible.
"""


def inspect(self, data, count):
    _helper_result = _lines_9_14(count, data, self)
    self.cost = _helper_result
    self.average = sum((v.price * v.amount for v in data)) / count
    update(self)


# WS201
def _lines_9_14(count, data, self):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum((a.price * b.price for a, b in zip(values, values[1:] + values[:1])))
    _helper_result = total / 4
    return _helper_result


# Was: self.cost = total / 4
# Now: self.cost = (total
# Now: / 4)
def inspect_2(self, data, count):
    _helper_result = _lines_23_29(count, data, self)
    self.cost = _helper_result
    self.average = sum((v.price * v.amount for v in data)) / count
    update(self)


# WS201
def _lines_23_29(count, data, self):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum((a.price * b.price for a, b in zip(values, values[1:] + values[:1])))
    _helper_result = total / 4
    return _helper_result
