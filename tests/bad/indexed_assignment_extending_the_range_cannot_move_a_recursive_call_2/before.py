"""Extending the range cannot move a recursive call.

A helper may compute the replacement while the caller owns the indexed store.

``Was`` compares with ``Tree`` in
bad/indexed_assignment_extending_the_range_cannot_move_a_recursive_call.
"""


# Was: rows[index] = self.expand(children)
# Now: rows[index] = self.format(children)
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
            rows[index] = self.format(children)
        return rows
