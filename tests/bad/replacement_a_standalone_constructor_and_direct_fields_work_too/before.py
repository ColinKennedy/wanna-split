"""A standalone constructor and direct fields work too.

All guarded edits apply to the value returned by the first call.
"""


def export(source, width, rotate):
    image = source.image
    check_format(image)
    image = resize(image)
    if width:
        scale = width / image.width
        image.height = round(image.height * scale)
        image.width = width
    if rotate:
        image.angle = 90
    return encode(image, source.format)
