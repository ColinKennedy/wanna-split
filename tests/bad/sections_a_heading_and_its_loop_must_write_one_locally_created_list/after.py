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


# Was: report = []
# Now: report = pending
def present_2(items, pending):
    report = _lines_22_27(items, pending)
    return publish(report, pending)


# WS201
def _lines_22_27(items, pending):
    report = pending
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return report


# Was: report = []
# Now: report = output()
def present_3(items, pending):
    report = _lines_34_39(items)
    return publish(report, pending)


# WS201
def _lines_34_39(items):
    report = output()
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return report


# Now: if pending:
# Now: report = pending
def present_4(items, pending):
    report = _lines_46_53(items, pending)
    return publish(report, pending)


# WS201
def _lines_46_53(items, pending):
    report = []
    if pending:
        report = pending
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return report


# Was: report.append('Title')
def present_5(items, pending):
    report = _lines_59_63(items)
    return publish(report, pending)


# WS201
def _lines_59_63(items):
    report = []
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return report


# Was: report.append(f'{index}: {name}')
# Now: report.extend(f'{index}: {name}')
def present_6(items, pending):
    report = _lines_70_75(items)
    return publish(report, pending)


# WS201
def _lines_70_75(items):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.extend(f'{index}: {name}')
    return report


# Was: name = item.name
# Now: name = render(item, report)
def present_7(items, pending):
    report = _lines_82_87(items)
    return publish(report, pending)


# WS201
def _lines_82_87(items):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = render(item, report)
        report.append(f'{index}: {name}')
    return report


# Now: emit(item)
def present_8(items, pending):
    report = _lines_93_99(items)
    return publish(report, pending)


# WS201
def _lines_93_99(items):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        emit(item)
        report.append(f'{index}: {name}')
    return report


# Now: report.clear()
def present_9(items, pending):
    report = _lines_105_111(items)
    return publish(report, pending)


# WS201
def _lines_105_111(items):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.clear()
        report.append(f'{index}: {name}')
    return report
