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
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    if any([matches(rule) for rule in rules]):
        label = label.title()
    package.save(label)
    return package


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
    raw = package.name
    clean = raw.strip()
    label = clean.lower()
    if any(matches(rule) for rule in rules):
        label = label.title()
    package.save(label)
    return package
