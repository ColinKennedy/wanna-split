"""A line report cannot accidentally move an extra statement.

Check the split planner without calling a model.
"""


def f(item):
    log(); raw = item.name; clean = raw.strip(); label = clean.upper()
    return label
