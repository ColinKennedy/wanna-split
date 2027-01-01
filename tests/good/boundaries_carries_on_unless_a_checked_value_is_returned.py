"""Carries on unless a checked value is returned.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    try:  # split
        url = package.revision['push_url'].strip().lower()
        if url:
            return url
    except KeyError:
        raise LookupError('No push URL', package.name)
    except TypeError:
        pass  # split

    publish(path, suffix)


def f_2(package, path, suffix):
    try:  # split
        url = package.revision['push_url'].strip().lower()
        if url is not None:
            return url
    except KeyError:
        raise LookupError('No push URL', package.name)
    except TypeError:
        pass  # split

    publish(path, suffix)


def f_3(package, path, suffix):
    try:  # split
        url = package.revision['push_url'].strip().lower()
        if not (url is None):
            return url
    except KeyError:
        raise LookupError('No push URL', package.name)
    except TypeError:
        pass  # split

    publish(path, suffix)
