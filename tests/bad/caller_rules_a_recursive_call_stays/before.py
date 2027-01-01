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
    entries = folder.entries
    visible = [entry for entry in entries if entry.name not in ignored]
    total = 0
    for entry in visible:
        if entry.is_folder:
            total += count_links(entry, ignored)
        else:
            total += entry.size
    folder.save(total)
    return total


# Was: def count_bytes(folder, ignored):
# Was: total += count_links(entry, ignored)
# Now: def count_bytes(self, folder, ignored):
# Now: total += self.count_links(entry, ignored)
def count_bytes_2(self, folder, ignored):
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
    entries = folder.entries
    visible = [entry for entry in entries if entry.name not in ignored]
    total = 0
    for entry in visible:
        if entry.is_folder:
            total += self.count_links(entry, ignored)
        else:
            total += entry.size
    folder.save(total)
    return total
