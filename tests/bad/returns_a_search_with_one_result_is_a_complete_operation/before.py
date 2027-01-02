"""A search with one result is a complete operation.

Ranges that finish the caller, and single statements that compute one value.
"""


def find_root(package, default):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    package.refresh()
    for entry in package.entries:
        path = entry.path
        parts = path.split('/')
        name = parts[-1]
        if name == package.name:
            root = path
            break
    else:
        root = default
    audit(package)
    return root.strip()
