"""A counter moves down.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def sync_folder(folder, remote):
    missing = _lines_8_15(folder, remote)
    copied = 0

    for path in missing:
        remote.upload(path, folder.read(path))
        copied += 1
        if copied % 2 == 0:
            remote.flush()

    if copied:
        remote.flush()

    remote.log(f"copied {copied} files")
    return copied


# WS201
def _lines_8_12(folder):
    names = sorted(folder.list())
    wanted = {}
    for name in names:
        content = folder.read(name)
        wanted[name] = digest(content)
    return wanted


# WS201
# Line 14 moves below line 15, proven safe: it only stores a constant in `copied`, which nothing it passes uses
def _lines_8_15(folder, remote):
    wanted = _lines_8_12(folder)
    known = remote.list()
    missing = [name for name in wanted if known.get(name) != wanted[name]]
    return missing
