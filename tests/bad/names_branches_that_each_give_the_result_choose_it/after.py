"""Branches that each give the result choose it.

Tell values that stay inside a range from names that the caller still needs.
"""


def label(size, bold):
    text = _lines_8_14(size)
    return style(text, bold)


def _lines_8_14(size):
    limit = size * 2  # split
    if limit > 9:
        text = 'large'
    elif limit > 4:
        text = 'medium'
    else:
        text = 'small'  # split
    return text


def label_2(size, bold):
    limit = size * 2
    text = _lines_20_25(limit)
    return style(text, bold)


def _lines_20_25(limit):
    if limit > 9:  # split
        text = 'large'
    elif limit > 4:
        text = 'medium'
    else:
        text = 'small'  # split
    return text
