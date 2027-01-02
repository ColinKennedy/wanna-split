"""A finally that can resume an error keeps its statements.

Ranges that finish the caller, and single statements that compute one value.

Falling off the end raises the original error again. A `return` hides it.

``Was`` compares with ``close`` in
bad/returns_a_finally_that_can_resume_an_error_keeps_its_statements.
"""


# Was: prepare()
# Now: return ''
def close(path, options):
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
    try:
        path.refresh()
    finally:
        return _lines_32_37(path)


# WS205
def _lines_32_37(path):
    document = parse(path)
    title = document['title']
    label = title.strip()
    if label:
        return label.upper()
    return ''
