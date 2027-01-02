"""Two effects in a row are not joined.

Check updates to values from outside a range, and helpers that give nothing
back.

No private value is in use between lines 5 and 6, even though `path` and
`marker` appear on both sides.
"""


def refresh(self):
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
    _lines_26_29(self)
    _lines_30_33(self)
    return self.finish()


# WS208
def _lines_26_29(self):
    path = self.first
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, path)


# WS208
def _lines_30_33(self):
    path = self.second
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, path)
