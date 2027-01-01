"""Extending the range cannot move a recursive call.

A helper may compute the replacement while the caller owns the indexed store.
"""


class Tree:
    def expand(self, rows):
        for index, row in enumerate(rows):
            if not row:
                continue
            children = _lines_12_16(row, self)
            rows[index] = self.expand(children)
        return rows


# WS201
def _lines_12_16(row, self):
    parts = row.split()
    size = len(parts)
    children = []
    for part in parts:
        children.append(self.child(part, size))
    return children


# Was: rows[index] = self.expand(children)
# Now: rows[index] = self.format(children)
class Tree_2:

    def expand(self, rows):
        for index, row in enumerate(rows):
            if not row:
                continue
            _helper_result = _lines_28_33(row, self)
            rows[index] = _helper_result
        return rows


# WS201
def _lines_28_33(row, self):
    parts = row.split()
    size = len(parts)
    children = []
    for part in parts:
        children.append(self.child(part, size))
    _helper_result = self.format(children)
    return _helper_result
