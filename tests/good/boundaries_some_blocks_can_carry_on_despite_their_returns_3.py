"""Some blocks can carry on despite their returns.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    with suppress(KeyError):  # split
        name = package.names['first'].strip().lower()
        return package.read(name, 'now')  # split

    publish(path, suffix)
