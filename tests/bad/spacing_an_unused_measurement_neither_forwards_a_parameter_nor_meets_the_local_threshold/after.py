"""An unused measurement neither forwards a parameter nor meets the local
threshold.

Keep repeated measurements in place without using them to justify a split.

``Was`` compares with ``join`` in
good/spacing_an_unused_measurement_neither_forwards_a_parameter_nor_meets_the_local_threshold_2.py.
"""


# Was: result.append(row)
# Now: value = pack(row)
# Now: result.append(value)
def join(rows):
    result = _lines_15_20(rows)
    return emit(result)


# WS201
def _lines_15_20(rows):
    result = []
    count = len(rows)
    for row in rows:
        if len(rows) > 1:
            value = pack(row)
            result.append(value)
    return result
