"""Keep independent argument rules next to plain field copies.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``configure`` in
good/caller_keep_independent_argument_rules_next_to_plain_field_copies_2.py.
"""


# Was: owner.options = options
# Now: owner.initialize(options)
def configure(owner, repetitions, **options):
    _lines_13_18(options, repetitions)
    owner.count = repetitions
    owner.initialize(options)


# WS204
def _lines_13_18(options, repetitions):
    if not isinstance(repetitions, int):
        raise TypeError()
    if repetitions < 1:
        raise ValueError()
    if any(k in options for k in ("name", "id")):
        raise ValueError()
