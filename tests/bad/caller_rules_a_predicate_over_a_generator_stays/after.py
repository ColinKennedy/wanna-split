"""A predicate over a generator stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.
"""


def publish(package, rules):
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
    label = _lines_26_28(package)
    if any([matches(rule) for rule in rules]):
        label = label.title()
    package.save(label)
    return package


# WS201
def _lines_26_28(package):
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    return label


def publish_2(package, rules):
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
    label = _lines_52_54(package)
    if any(matches(rule) for rule in rules):
        label = label.title()
    package.save(label)
    return package


# WS201
def _lines_52_54(package):
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    return label
