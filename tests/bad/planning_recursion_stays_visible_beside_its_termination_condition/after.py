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


# Was: def describe(node):
# Was: lines.extend(describe(child))
# Now: def describe(self, node):
# Now: lines.extend(self.describe(child))
def describe_2(self, node):
    line = _lines_24_26(node)
    if not node.children:
        return [line]
    lines = [line]
    for child, prefix in node.children:
        lines.extend(self.describe_2(child))
    return lines


# WS201
def _lines_24_26(node):
    raw = node.label
    name = raw.strip()
    line = name.title()
    return line
