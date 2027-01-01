"""An effect is described without a result.

Check updates to values from outside a range, and helpers that give nothing
back.

Nothing that the caller passed in changes, so say nothing about it.

``Was`` compares with ``remove`` in
bad/effects_private_steps_that_end_in_an_effect_form_one_operation.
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
    _lines_31_35(name, self)
    return True


# WS209
def _lines_31_35(name, self):
    path = join(self.location, name)
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, None)
        self.clear()


# Was: self.clear()
# Now: prepare()
def remove_2(self, name):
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
    prepare()
    if self.locked:
        raise Locked(name)
    self.repository.remove_2(name)
    _lines_60_63(name, self)
    return True


# WS208
def _lines_60_63(name, self):
    path = join(self.location, name)
    marker = join(path, SUFFIX)
    if exists(marker):
        utime(marker, None)
