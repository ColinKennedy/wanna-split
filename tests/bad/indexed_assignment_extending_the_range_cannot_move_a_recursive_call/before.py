"""Extending the range cannot move a recursive call.

A helper may compute the replacement while the caller owns the indexed store.
"""


class Tree:
    def expand(self, rows):
        for index, row in enumerate(rows):
            if not row:
                continue
            parts = row.split()
            size = len(parts)
            children = []
            for part in parts:
                children.append(self.child(part, size))
            rows[index] = self.expand(children)
        return rows


# Was: rows[index] = self.expand(children)
# Now: rows[index] = self.format(children)
class Tree_2:
    def expand(self, rows):
        for index, row in enumerate(rows):
            if not row:
                continue
            parts = row.split()
            size = len(parts)
            children = []
            for part in parts:
                children.append(self.child(part, size))
            rows[index] = self.format(children)
        return rows
