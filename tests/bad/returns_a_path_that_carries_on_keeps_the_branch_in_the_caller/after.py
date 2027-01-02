"""A path that carries on keeps the branch in the caller.

Ranges that finish the caller, and single statements that compute one value.

The last statement can be skipped, so the caller would stop too early.
"""


def first(records, limit):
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
    prepare()
    while records:
        name = _lines_27_29(limit, records)
        if name:
            return name.strip()
    return limit


# WS201
def _lines_27_29(limit, records):
    record = records.pop()
    fields = record.split(limit)
    name = fields[0]
    return name
