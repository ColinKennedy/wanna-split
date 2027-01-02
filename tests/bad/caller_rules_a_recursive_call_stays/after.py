"""A recursive call stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.
"""


def count_bytes(folder, ignored):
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
    prepare()
    prepare()
    total = _lines_23_30(folder, ignored)
    folder.save(total)
    return total


# WS201
def _lines_23_30(folder, ignored):
    entries = folder.entries
    visible = [entry for entry in entries if entry.name not in ignored]
    total = 0
    for entry in visible:
        if entry.is_folder:
            total += count_links(entry, ignored)
        else:
            total += entry.size
    return total
