"""A suppressed binding or unrelated second effect must stay visible.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``copy`` in
bad/mutation_one_read_feeds_the_same_two_consumers_without_escaping_the_outer_resource.
"""


# Was: part = incoming.next_part(limit)
# Now: part = incoming.next_part(source.rate)
def copy(source):
    with source.checkout() as path:
        extra = None
        with tolerate(ValueError):
            extra = optional_log()
        main = create_log()
        limit = 64
        with path.stream() as incoming:
            while True:
                part = incoming.next_part(source.rate)
                if not part:
                    break
                if extra:
                    extra.record(part)
                main.record(part)
        return main.finalize(), extra
