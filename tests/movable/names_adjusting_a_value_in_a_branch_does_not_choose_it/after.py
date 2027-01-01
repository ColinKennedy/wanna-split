"""Adjusting a value in a branch does not choose it.

Tell values that stay inside a range from names that the caller still needs.
"""


def label(size, bold):
    text = _lines_8_10(bold, size)
    return style(text)


def _lines_8_10(bold, size):
    text = str(size)  # split
    if bold:
        text = text.upper()  # split
    return text
