"""A sort key in the display loop leaves the producer available.

The callback stays at its original site, with its late-bound names.
"""


def show(records):
    groups = _lines_8_12(records)
    lines = []
    for year, name in sorted(groups.items(), key=lambda pair: pair[0]):
        lines.append(format_row(year, name))
    print(lines)


# WS201
def _lines_8_12(records):
    groups = {}
    for record in records:
        timestamp = record.created
        year = timestamp.year
        groups[year] = record.name
    return groups
