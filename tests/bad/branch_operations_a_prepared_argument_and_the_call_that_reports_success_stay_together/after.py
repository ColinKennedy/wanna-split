"""A prepared argument and the call that reports success stay together.

Leave selection in the caller, including enclosing loops and handlers.
"""


def export(data, target):
    saved = _lines_8_13(data, target)
    return summary(data, saved)


# WS201
def _lines_8_13(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return saved
