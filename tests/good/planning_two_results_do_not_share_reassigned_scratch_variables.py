"""Two results do not share reassigned scratch variables.

Check the split planner without calling a model.
"""


def run(args):
    data = args.add
    names = []
    for entry in data:
        part = parse(entry)
        names.append(part.name)
    add = tuple(names)
    data = args.drop
    names = []
    for entry in data:
        part = parse(entry)
        names.append(part.name)
    drop = tuple(names)
    return apply(add, drop)
