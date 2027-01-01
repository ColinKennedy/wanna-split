"""Some blocks can carry on despite their returns.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    while package.is_open:  # split
        while True:
            if package.has('text'):
                break
            return package.read('text', 'now')  # split

    publish(path, suffix)
