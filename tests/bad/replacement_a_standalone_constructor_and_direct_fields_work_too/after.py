"""A standalone constructor and direct fields work too.

All guarded edits apply to the value returned by the first call.
"""


def export(source, width, rotate):
    image = source.image
    check_format(image)
    image = _lines_10_16(image, rotate, width)
    return encode(image, source.format)


# WS202
def _lines_10_16(image, rotate, width):
    image = resize(image)
    if width:
        scale = width / image.width
        image.height = round(image.height * scale)
        image.width = width
    if rotate:
        image.angle = 90
    return image
