"""Branches that each give the result choose it.

Tell values that stay inside a range from names that the caller still needs.
"""


def label(size, bold):
    limit = size * 2
    text = _lines_9_14(limit)
    return style(text, bold)


def _lines_9_14(limit):
    if limit > 9:  # split
        text = 'large'
    elif limit > 4:
        text = 'medium'
    else:
        text = 'small'  # split
    return text
