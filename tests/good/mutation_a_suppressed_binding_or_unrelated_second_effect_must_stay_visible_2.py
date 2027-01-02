"""A suppressed binding or unrelated second effect must stay visible.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``copy`` in
bad/mutation_one_read_feeds_the_same_two_consumers_without_escaping_the_outer_resource.
"""


# Was: extra = None
# Now: if enabled:
# Now: extra = None
def copy(source):
    with source.checkout() as path:
        if enabled:
            extra = None
        with tolerate(ValueError):
            extra = optional_log()
        main = create_log()
        limit = 64
        with path.stream() as incoming:
            while True:
                part = incoming.next_part(limit)
                if not part:
                    break
                if extra:
                    extra.record(part)
                main.record(part)
        return main.finalize(), extra
