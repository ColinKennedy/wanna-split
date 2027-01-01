"""A counter moves down.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def sync_folder(folder, remote):
    names = sorted(folder.list())
    wanted = {}
    for name in names:
        content = folder.read(name)
        wanted[name] = digest(content)
    known = remote.list()
    copied = 0
    missing = [name for name in wanted if known.get(name) != wanted[name]]

    for path in missing:
        remote.upload(path, folder.read(path))
        copied += 1
        if copied % 2 == 0:
            remote.flush()

    if copied:
        remote.flush()

    remote.log(f"copied {copied} files")
    return copied
