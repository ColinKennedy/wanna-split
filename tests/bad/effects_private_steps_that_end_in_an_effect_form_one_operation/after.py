"""Private steps that end in an effect form one operation.

Check updates to values from outside a range, and helpers that give nothing
back.
"""


def remove(self, name):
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
    prepare()
    if self.locked:
        raise Locked(name)
    self.repository.remove(name)
    _lines_26_30(name, self)
    return True


# WS209
def _lines_26_30(name, self):
    path = join(self.location, name)
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, None)
        self.clear()
