"""An eager reshape returns the complete result after the guards.

A named stage can hide an eager intermediate list that has no binding.
"""


def transpose(table):
    if not table.valid:
        raise ValueError()
    return _lines_10_12(table)


# WS205
def _lines_10_12(table):
    width = len(table.columns)
    return arrange([[cell for row in table.column(i) for cell in row]
                    for i in range(width)])
