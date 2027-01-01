"""An arbitrary slice with effects stays silent.

Check updates to values from outside a range, and helpers that give nothing
back.

Only one private name is handed on. This reads fine in the caller.

The caller still needs one of the names.

The last step does not use what the others prepared.

Too much would have to be passed in.

``Was`` compares with ``remove`` in
bad/effects_private_steps_that_end_in_an_effect_form_one_operation.
"""


# Was: if exists(marker):
# Was: utime(marker, None)
# Now: if self.ready:
# Now: log(name)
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
    path = join(self.location, name)
    marker = join(path, SUFFIX)
    if self.ready:
        log(name)
        self.clear()
    return True
