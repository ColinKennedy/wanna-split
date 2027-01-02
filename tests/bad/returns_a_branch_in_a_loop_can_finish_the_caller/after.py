"""A branch in a loop can finish the caller.

Ranges that finish the caller, and single statements that compute one value.
"""


def first(records):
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
    for record in records:
        if record.ready:
            return _lines_25_28(record)
        record.refresh()
    return ''


# WS205
def _lines_25_28(record):
    fields = record.text.split()
    name = fields[0]
    label = name.strip()
    return label.upper()
