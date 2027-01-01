"""Do not hide a reused sum or move a second calculation.

Complete scans can hide local decisions while leaving the caller's next step
visible.
"""


def inspect(self, data, count):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum(a.price * b.price for a, b in zip(values, values[index():] + values[:1]))
    self.cost = total / 4
    self.average = sum(v.price * v.amount for v in data) / count
    update(self)


def inspect_2(self, data, count):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum(other.price * b.price for a, b in zip(values, values[1:] + values[:1]))
    self.cost = total / 4
    self.average = sum(v.price * v.amount for v in data) / count
    update(self)


def inspect_3(self, data, count):
    total = 0
    stops = self.offsets[1:] + [count]
    for lo, hi in zip(self.offsets, stops):
        values = data[lo:hi]
        total += sum(a.calculate() * b.price for a, b in zip(values, values[1:] + values[:1]))
    self.cost = total / 4
    self.average = sum(v.price * v.amount for v in data) / count
    update(self)
