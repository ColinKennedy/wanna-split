"""Knows that suppress lets other errors through.

Check the candidate boundaries before the planner ranks or rejects them.

Only the handler reads `suffix`, and only an error that got out runs it.
"""


def f(package, path, suffix):
    _lines_10_15(package, suffix)

    publish(path, suffix)


def _lines_10_15(package, suffix):
    try:  # split
        with suppress(KeyError):
            raise ValueError('Something', 'went', 'wrong', 'in', package)
    except ValueError:
        label = package.name.strip().lower().title()
        show('It failed for', label, 'after', package.count, 'tries', suffix)  # split
