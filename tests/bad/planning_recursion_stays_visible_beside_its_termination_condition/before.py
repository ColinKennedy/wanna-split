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


# Was: def describe(node):
# Was: lines.extend(describe(child))
# Now: def describe(self, node):
# Now: lines.extend(self.describe(child))
def describe_2(self, node):
    raw = node.label
    name = raw.strip()
    line = name.title()
    if not node.children:
        return [line]
    lines = [line]
    for child, prefix in node.children:
        lines.extend(self.describe_2(child))
    return lines
