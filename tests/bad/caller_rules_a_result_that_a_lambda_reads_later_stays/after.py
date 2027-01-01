"""A result that a lambda reads later stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.
"""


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
    label = _lines_28_30(package)
    queue.add(label)
    return package


# WS201
def _lines_28_30(package):
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    return label
