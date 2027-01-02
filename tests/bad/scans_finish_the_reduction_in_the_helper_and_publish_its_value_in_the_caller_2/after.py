"""Finish the reduction in the helper and publish its value in the caller.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``inspect`` in
bad/scans_finish_the_reduction_in_the_helper_and_publish_its_value_in_the_caller.
"""


# Was: self.cost = total / 4
# Now: self.cost = (total
# Now: / 4)
def inspect(self, data, count):
    _helper_result = _lines_15_21(count, data, self)
    self.cost = _helper_result
    self.average = sum((v.price * v.amount for v in data)) / count
    update(self)


# WS201
def _lines_15_21(count, data, self):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum((a.price * b.price for a, b in zip(values, values[1:] + values[:1])))
    _helper_result = total / 4
    return _helper_result
