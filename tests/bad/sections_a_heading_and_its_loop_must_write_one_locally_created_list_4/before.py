"""A heading and its loop must write one locally created list.

A caller can own a report without owning every formatting decision.

A helper that returns the complete report is also reasonable here.

``Was`` compares with ``present`` in
bad/sections_a_heading_and_its_loop_must_write_one_locally_created_list.
"""


# Now: if pending:
# Now: report = pending
def present(items, pending):
    report = []
    if pending:
        report = pending
    report.append('Title')
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)
