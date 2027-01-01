"""A replaced parameter is reused and never forgotten.

Tell values that stay inside a range from names that the caller still needs.
"""


def show(size, unit):
    size = 3  # split
    text = pad(size)  # split
    return join(text, unit)
