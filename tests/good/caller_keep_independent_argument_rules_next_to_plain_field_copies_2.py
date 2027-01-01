"""Keep independent argument rules next to plain field copies.

A useful helper leaves another meaningful step in its caller.
"""


def configure(owner, repetitions, **options):
    if not isinstance(repetitions, int):
        raise TypeError()
    if repetitions < 1:
        raise ValueError()
    if any(k in options for k in ("name", "id")):
        raise ValueError()
    owner.count = repetitions
    owner.options = options
