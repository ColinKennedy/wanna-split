"""Two independent attempts can use the same temporary name.

Leave selection in the caller, including enclosing loops and handlers.
"""


def export(data, target):
    saved = _lines_8_13(data, target)
    with lock():
        finalize(data)
    backup = None
    if requested():
        backup = _lines_18_23(data, target)
    return summary(saved, backup)


# WS201
def _lines_8_13(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return saved


# WS201
def _lines_18_23(data, target):
    folder = temporary_directory(prefix='backup')
    backup = True
    try:
        storage.publish(data, folder, destination=target)
    except RuntimeError:
        backup = False
    return backup
