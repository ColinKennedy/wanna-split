"""Distinguishes async work from ordinary statements.

Check the candidate boundaries before the planner ranks or rejects them.
"""


async def f(items, path):
    names = set()  # split
    async for item in items:
        if item.is_ready and item.name and item.size > 10:
            names.add(item.name.strip().lower().title())  # split

    with open(path, 'w') as handler:
        for name in sorted(names):
            handler.write(name + 'line' + 'suffix')
