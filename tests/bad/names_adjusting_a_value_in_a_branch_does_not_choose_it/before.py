"""Adjusting a value in a branch does not choose it.

Tell values that stay inside a range from names that the caller still needs.
"""


def label(size, bold):
    text = str(size)  # split
    if bold:
        text = text.upper()  # split
    return style(text)


def label_2(text, bold):
    if bold:  # split
        text = text.upper()
    else:
        text = text.lower()  # split
    return style(text)
