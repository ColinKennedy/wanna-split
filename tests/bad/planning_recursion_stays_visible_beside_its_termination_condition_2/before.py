"""Recursion stays visible beside its termination condition.

Check the split planner without calling a model.

``Was`` compares with ``describe`` in
bad/planning_recursion_stays_visible_beside_its_termination_condition.
"""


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
