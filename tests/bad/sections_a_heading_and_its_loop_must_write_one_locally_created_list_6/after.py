"""A heading and its loop must write one locally created list.

A caller can own a report without owning every formatting decision.

A helper that returns the complete report is also reasonable here.

``Was`` compares with ``present`` in
bad/sections_a_heading_and_its_loop_must_write_one_locally_created_list.
"""


# Was: report.append(f'{index}: {name}')
# Now: report.extend(f'{index}: {name}')
def present(items, pending):
    report = _lines_15_20(items)
    return publish(report, pending)


# WS201
def _lines_15_20(items):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.extend(f'{index}: {name}')
    return report
