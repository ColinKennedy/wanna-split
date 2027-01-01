"""A different sentinel and offset can produce tuple records.

The input lookup and a final conversion to a different coordinate system.
"""


def corners(image):
    bounds = detect(image)
    absent = bounds is None
    if absent:
        return ()
    return (('left', bounds[2] - 5), ('right', bounds[3] - 5))
