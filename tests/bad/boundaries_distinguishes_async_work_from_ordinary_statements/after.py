"""Distinguishes async work from ordinary statements.

Check the candidate boundaries before the planner ranks or rejects them.
"""


async def f(items, path):
    names = set()
    async for item in items:
        if item.is_ready and item.name and item.size > 10:
            names.add(item.name.strip().lower().title())

    _lines_13_15(names, path)


def _lines_13_15(names, path):
    with open(path, 'w') as handler:  # split
        for name in sorted(names):
            handler.write(name + 'line' + 'suffix')  # split
