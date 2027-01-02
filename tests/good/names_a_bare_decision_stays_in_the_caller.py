"""A bare decision stays in the caller.

Tell values that stay inside a range from names that the caller still needs.

Without the limit, there is nothing to hide but the decision itself.
"""


def label(size, bold):
    if size > 9:
        text = 'large'
    elif size > 4:
        text = 'medium'
    else:
        text = 'small'
    return style(text, bold)
