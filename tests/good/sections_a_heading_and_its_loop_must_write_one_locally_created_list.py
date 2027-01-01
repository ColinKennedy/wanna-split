"""A heading and its loop must write one locally created list.

A caller can own a report without owning every formatting decision.

A helper that returns the complete report is also reasonable here.

``Was`` compares with ``present`` in
bad/sections_a_heading_and_its_loop_must_write_one_locally_created_list.
"""


# Was: def present(items, pending):
# Was: report = []
# Now: def present(items, pending, report):
def present(items, pending, report):
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Now: pending.append(item)
def present_2(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        pending.append(item)
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Now: del pending[0]
def present_3(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        del pending[0]
        report.append(f'{index}: {name}')
    return publish(report, pending)


# Now: pending = []
def present_4(items, pending):
    report = []
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        pending = []
        report.append(f'{index}: {name}')
    return publish(report, pending)
