"""A sort key in the display loop leaves the producer available.

The callback stays at its original site, with its late-bound names.
"""


def show(records):
    groups = {}
    for record in records:
        timestamp = record.created
        year = timestamp.year
        groups[year] = record.name
    lines = []
    for year, name in sorted(groups.items(), key=lambda pair: pair[0]):
        lines.append(format_row(year, name))
    print(lines)
