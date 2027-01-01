"""A value that is never None needs no flag.

Every exit of the branch returns a constant.
"""


def matches(left, right, compare):
    if compare is not None:
        mine = left.edges
        others = right.edges
        if len(mine) != len(others):
            return False
        for name in mine:
            if name not in others:
                return False
            if not compare(mine[name], others[name]):
                return False
    return left.size == right.size
