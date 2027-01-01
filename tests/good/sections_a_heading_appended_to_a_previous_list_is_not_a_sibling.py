"""A heading appended to a previous list is not a sibling.

A caller can own a report without owning every formatting decision.

``Was`` compares with ``present`` in
bad/sections_a_heading_and_its_loop_must_write_one_locally_created_list.
"""


# Now: flush(report)
# Now: report = []
# Now: debug(report)
def present(items, pending):
    report = []
    report.append('Title')
    flush(report)
    report = []
    debug(report)
    report.append(f'{len(items)} rows')
    for index, item in enumerate(items):
        name = item.name
        report.append(f'{index}: {name}')
    return publish(report, pending)
