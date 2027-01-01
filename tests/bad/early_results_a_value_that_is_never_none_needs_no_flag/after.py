"""A value that is never None needs no flag.

Every exit of the branch returns a constant.
"""


def matches(left, right, compare):
    if compare is not None:
        result = _lines_9_17(compare, left, right)
        if result is not None:
            return result
    return left.size == right.size


# WS206
def _lines_9_17(compare, left, right):
    mine = left.edges
    others = right.edges
    if len(mine) != len(others):
        return False
    for name in mine:
        if name not in others:
            return False
        if not compare(mine[name], others[name]):
            return False
