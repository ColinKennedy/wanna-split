"""An early return cannot also give back a value for the caller.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package):
    return _lines_8_11(package)


def _lines_8_11(package):
    text = package.read().strip().lower()  # split
    if not text:
        return False  # split
    save(text)


def f_2(package):
    text = package.read().strip().lower()
    return _lines_16_18(text)


def _lines_16_18(text):
    if not text:  # split
        return False  # split
    save(text)
