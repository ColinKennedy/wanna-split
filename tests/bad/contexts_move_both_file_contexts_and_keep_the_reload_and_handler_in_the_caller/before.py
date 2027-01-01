"""Move both file contexts and keep the reload and handler in the caller.

A manager may suppress an exception even when its name gives no hint.
"""


def publish(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


def publish_2(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with open(doc.path, 'w') as out:
            out.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc
