"""Some blocks can carry on despite their returns.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    match package.kind:  # split
        case 'wheel':
            return package.read('wheel', 'now')
        case 'egg':
            return package.read('egg', 'then')  # split

    publish(path, suffix)
