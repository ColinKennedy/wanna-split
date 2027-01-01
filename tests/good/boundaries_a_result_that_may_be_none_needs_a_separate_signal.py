"""A result that may be none needs a separate signal.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if is_cached:
            return url  # split

    publish(path, suffix)
