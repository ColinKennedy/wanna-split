"""A widely connected statement stays inline.

Ranges that finish the caller, and single statements that compute one value.

``Was`` compares with ``find_root`` in
bad/returns_a_search_with_one_result_is_a_complete_operation.
"""


def find_root(package, default, offset, mark):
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
        parts = path.split(mark)
        name = parts[offset]
        if name == package.name:
            root = path
            break
    else:
        root = default
    audit(package)
    return root.strip()


# Was: return root.strip()
# Now: return root.strip(name)
def find_root_2(package, default):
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
    return root.strip(name)
