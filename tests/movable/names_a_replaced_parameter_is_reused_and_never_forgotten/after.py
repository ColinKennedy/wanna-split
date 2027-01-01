"""A replaced parameter is reused and never forgotten.

Tell values that stay inside a range from names that the caller still needs.
"""


def show(size, unit):
    text = _lines_8_9()
    return join(text, unit)


def _lines_8_9():
    size = 3  # split
    text = pad(size)  # split
    return text
