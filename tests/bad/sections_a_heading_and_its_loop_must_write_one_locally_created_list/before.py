"""A heading and its loop must write one locally created list.

A caller can own a report without owning every formatting decision.

A helper that returns the complete report is also reasonable here.
"""


def present(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)
