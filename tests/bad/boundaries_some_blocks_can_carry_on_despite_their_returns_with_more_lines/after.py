"""Some blocks can carry on despite their returns.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    return _lines_8_14(package, path, suffix)


def _lines_8_14(package, path, suffix):
    while package.is_open:  # split
        while True:
            if package.has('text'):
                break
            return package.read('text', 'now')  # split

    publish(path, suffix)


def f_2(package, path, suffix):
    return _lines_18_24(package, path, suffix)


def _lines_18_24(package, path, suffix):
    match package.kind:  # split
        case 'wheel':
            return package.read('wheel', 'now')
        case 'egg':
            return package.read('egg', 'then')  # split

    publish(path, suffix)


def f_3(package, path, suffix):
    return _lines_28_32(package, path, suffix)


def _lines_28_32(package, path, suffix):
    with suppress(KeyError):  # split
        name = package.names['first'].strip().lower()
        return package.read(name, 'now')  # split

    publish(path, suffix)


def f_4(package, path, suffix):
    return _lines_36_40(package, path, suffix)


def _lines_36_40(package, path, suffix):
    with package.connect('some', 'server') as server:  # split
        name = package.names['first'].strip().lower()
        return server.read(name, 'now')  # split

    publish(path, suffix)
