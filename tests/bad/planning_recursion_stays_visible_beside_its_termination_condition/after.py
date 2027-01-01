"""Recursion stays visible beside its termination condition.

Check the split planner without calling a model.
"""


def describe(node):
    line = _lines_8_10(node)
    if not node.children:
        return [line]
    lines = [line]
    for child, prefix in node.children:
        lines.extend(describe(child))
    return lines


# WS201
def _lines_8_10(node):
    raw = node.label
    name = raw.strip()
    line = name.title()
    return line
