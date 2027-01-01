"""Move both file contexts and keep the reload and handler in the caller.

A manager may suppress an exception even when its name gives no hint.
"""


def publish(doc, policy):
    try:
        prepare(doc)
        _lines_10_15(doc, policy)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# WS208
def _lines_10_15(doc, policy):
    with open(doc.path, encoding='utf8') as stream:
        source = stream.read()
    rendered = render(policy, source)
    with unlock(parent(doc.path)):
        with atomic_write(doc.path) as stream:
            stream.write(rendered)


def publish_2(doc, policy):
    try:
        prepare(doc)
        _lines_25_29(doc, policy)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# WS208
def _lines_25_29(doc, policy):
    with open(doc.path, encoding='utf8') as stream:
        source = stream.read()
    rendered = render(policy, source)
    with open(doc.path, 'w') as out:
        out.write(rendered)
