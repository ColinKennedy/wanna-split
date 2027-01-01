"""An unused measurement neither forwards a parameter nor meets the local
threshold.

Keep repeated measurements in place without using them to justify a split.
"""


def join(rows):
    result = []
    count = len(rows)
    for row in rows:
        if len(rows) > 1:
            result.append(row)
    return emit(result)
