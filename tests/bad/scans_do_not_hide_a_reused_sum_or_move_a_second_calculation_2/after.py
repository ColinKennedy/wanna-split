"""Do not hide a reused sum or move a second calculation.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``inspect`` in
bad/scans_finish_the_reduction_in_the_helper_and_publish_its_value_in_the_caller.
"""


# Was: self.cost = total / 4
# Now: self.cost = total / factor()
def inspect(self, data, count):
    total = _lines_14_18(count, data, self)
    self.cost = total / factor()
    self.average = sum(v.price * v.amount for v in data) / count
    update(self)


# WS201
def _lines_14_18(count, data, self):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum(a.price * b.price for a, b in zip(values, values[1:] + values[:1]))
    return total
