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


# Was: report = []
# Now: report = pending
def present_2(items, pending):
    report = pending
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Was: report = []
# Now: report = output()
def present_3(items, pending):
    report = output()
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Now: if pending:
# Now: report = pending
def present_4(items, pending):
    report = []
    if pending:
        report = pending
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Was: report.append('Title')
def present_5(items, pending):
    report = []
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Was: report.append(f'{index}: {name}')
# Now: report.extend(f'{index}: {name}')
def present_6(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.extend(f'{index}: {name}')
    return publish(report, pending)


# Was: name = item.name
# Now: name = render(item, report)
def present_7(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = render(item, report)
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Now: emit(item)
def present_8(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        emit(item)
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Now: report.clear()
def present_9(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.clear()
        report.append(f'{index}: {name}')
    return publish(report, pending)
