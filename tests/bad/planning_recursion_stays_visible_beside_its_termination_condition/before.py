"""Recursion stays visible beside its termination condition.

Check the split planner without calling a model.
"""


def describe(node):
    raw = node.label
    name = raw.strip()
    line = name.title()
    if not node.children:
        return [line]
    lines = [line]
    for child, prefix in node.children:
        lines.extend(describe(child))
    return lines
