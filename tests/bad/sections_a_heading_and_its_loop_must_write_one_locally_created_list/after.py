"""A heading and its loop must write one locally created list.

A caller can own a report without owning every formatting decision.

A helper that returns the complete report is also reasonable here.
"""


def present(items, pending):
    report = []
    report.append('Title')
    _lines_12_15(items, report)
    return publish(report, pending)


# WS209
def _lines_12_15(items, report):
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
