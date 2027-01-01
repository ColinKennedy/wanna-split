"""Branches that each give the result choose it.

Tell values that stay inside a range from names that the caller still needs.
"""


def label(size, bold):
    limit = size * 2  # split
    if limit > 9:
        text = 'large'
    elif limit > 4:
        text = 'medium'
    else:
        text = 'small'  # split
    return style(text, bold)


def label_2(size, bold):
    limit = size * 2
    if limit > 9:  # split
        text = 'large'
    elif limit > 4:
        text = 'medium'
    else:
        text = 'small'  # split
    return style(text, bold)
