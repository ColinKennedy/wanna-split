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
        record = records.pop()
        fields = record.split(limit)
        name = fields[0]
        if name:
            return name.strip()
    return limit
