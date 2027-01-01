"""A result that may be none needs a separate signal.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    return _lines_8_13(package, path, suffix)


def _lines_8_13(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if is_cached:
            return url  # split

    publish(path, suffix)


# Was: if is_cached:
# Was: return url
# Now: if url:
# Now: return other
def f_2(package, path, suffix):
    return _lines_21_26(package, path, suffix)


def _lines_21_26(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if url:
            return other  # split

    publish(path, suffix)


# Now: if url:
# Now: url = package.find()
def f_3(package, path, suffix):
    return _lines_32_39(package, path, suffix)


def _lines_32_39(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if url:
            url = package.find()
        if is_cached:
            return url  # split

    publish(path, suffix)


# Was: return url
# Now: return None
def f_4(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if is_cached:
            return None  # split

    publish(path, suffix)


# Was: return url
# Now: return
def f_5(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if is_cached:
            return  # split

    publish(path, suffix)


# Was: if is_cached:
# Was: return url
# Now: if part.is_done(url):
# Now: return part.result
def f_6(package, path, suffix):
    return _lines_69_74(package, path, suffix)


def _lines_69_74(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if part.is_done(url):
            return part.result  # split

    publish(path, suffix)
