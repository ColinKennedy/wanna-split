"""An import alias can replace the list.

A caller can own a report without owning every formatting decision.

``Was`` compares with ``present`` in
bad/sections_a_heading_and_its_loop_must_write_one_locally_created_list.
"""


# Now: if pending:
# Now: from notifications import queue as report
# Now: debug(report)
def present(items, pending):
    report = []
    report.append('Title')
    if pending:
        from notifications import queue as report
    debug(report)
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)
