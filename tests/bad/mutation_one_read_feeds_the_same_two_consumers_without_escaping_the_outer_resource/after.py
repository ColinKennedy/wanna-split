"""One read feeds the same two consumers without escaping the outer resource.

Mutations belong to one operation only when its inputs and effects stay
visible.
"""


def copy(source):
    with source.checkout() as path:
        extra = None
        with tolerate(ValueError):
            extra = optional_log()
        main = create_log()
        _lines_14_22(extra, main, path)
        return main.finalize(), extra


# WS209, changes extra, main
def _lines_14_22(extra, main, path):
    limit = 64
    with path.stream() as incoming:
        while True:
            part = incoming.next_part(limit)
            if not part:
                break
            if extra:
                extra.record(part)
            main.record(part)
