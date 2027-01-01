"""A suppressed binding or unrelated second effect must stay visible.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``copy`` in
bad/mutation_one_read_feeds_the_same_two_consumers_without_escaping_the_outer_resource.
"""


# Was: extra = None
def copy(source):
    with source.checkout() as path:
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


# Was: extra = None
# Now: if enabled:
# Now: extra = None
def copy_2(source):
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


# Was: main.record(part)
# Now: main.finalize(part)
def copy_3(source):
    with source.checkout() as path:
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
                main.finalize(part)
        return main.finalize(), extra


# Was: extra.record(part)
# Now: extra.record(other)
def copy_4(source):
    with source.checkout() as path:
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
                    extra.record(other)
                main.record(part)
        return main.finalize(), extra


# Was: if extra:
# Now: if enabled:
def copy_5(source):
    with source.checkout() as path:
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
                if enabled:
                    extra.record(part)
                main.record(part)
        return main.finalize(), extra


# Was: part = incoming.next_part(limit)
# Now: part = incoming.next_part(source.rate)
def copy_6(source):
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


# Was: with path.stream() as incoming:
# Now: with path.pop() as incoming:
def copy_7(source):
    with source.checkout() as path:
        extra = None
        with tolerate(ValueError):
            extra = optional_log()
        main = create_log()
        limit = 64
        with path.pop() as incoming:
            while True:
                part = incoming.next_part(limit)
                if not part:
                    break
                if extra:
                    extra.record(part)
                main.record(part)
        return main.finalize(), extra


# Was: part = incoming.next_part(limit)
# Now: part = incoming.pop(limit)
def copy_8(source):
    with source.checkout() as path:
        extra = None
        with tolerate(ValueError):
            extra = optional_log()
        main = create_log()
        limit = 64
        with path.stream() as incoming:
            while True:
                part = incoming.pop(limit)
                if not part:
                    break
                if extra:
                    extra.record(part)
                main.record(part)
        return main.finalize(), extra


# Was: return main.finalize(), extra
# Now: return part, main.finalize(), extra
def copy_9(source):
    with source.checkout() as path:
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
        return part, main.finalize(), extra
