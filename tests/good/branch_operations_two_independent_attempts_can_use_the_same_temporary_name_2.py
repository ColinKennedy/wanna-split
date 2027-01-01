"""Two independent attempts can use the same temporary name.

Leave selection in the caller, including enclosing loops and handlers.
"""


def export(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    with lock():
        finalize(folder)
    backup = None
    if requested():
        folder = temporary_directory(prefix='backup')
        backup = True
        try:
            storage.publish(data, folder, destination=target)
        except RuntimeError:
            backup = False
    return summary(saved, backup)
