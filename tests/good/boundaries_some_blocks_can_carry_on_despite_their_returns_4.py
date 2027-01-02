"""Some blocks can carry on despite their returns.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    with package.connect('some', 'server') as server:  # split
        name = package.names['first'].strip().lower()
        return server.read(name, 'now')  # split

    publish(path, suffix)
