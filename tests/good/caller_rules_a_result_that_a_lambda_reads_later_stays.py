"""A result that a lambda reads later stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

``Was`` compares with ``publish`` in
bad/caller_rules_a_result_that_a_lambda_reads_later_stays.
"""


# Was: queue.add(label)
# Now: queue.add(lambda: label)
def publish(package, queue):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    queue.add(lambda: label)
    return package
