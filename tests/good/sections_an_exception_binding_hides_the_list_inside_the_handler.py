"""An exception binding hides the list inside the handler.

A caller can own a report without owning every formatting decision.
"""


def present(items, pending):
    report = []
    report.append('Title')
    try:
        prepare(pending)
    except InvalidReport as report:
        report.append(f'{len(items)} rows')
        for index, item in enumerate(items):
            name = item.name
            report.append(f'{index}: {name}')
        return publish(report, pending)
