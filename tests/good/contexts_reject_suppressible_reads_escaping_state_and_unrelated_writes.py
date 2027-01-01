"""Reject suppressible reads escaping state and unrelated writes.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``publish`` in
bad/contexts_move_both_file_contexts_and_keep_the_reload_and_handler_in_the_caller.
"""


# Was: def publish(doc, policy):
# Now: def publish(doc, policy, open):
def publish(doc, policy, open):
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


# Was: with open(doc.path, encoding='utf8') as stream:
# Now: with maybe_open(doc.path, encoding='utf8') as stream:
def publish_2(doc, policy):
    try:
        prepare(doc)
        with maybe_open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# Was: prepare(doc)
# Now: source = previous(doc)
def publish_3(doc, policy):
    try:
        source = previous(doc)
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


def publish_4(doc):
    try:
        with guard():
            policy = get_policy()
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


# Was: report(doc)
# Now: report(doc, stream)
def publish_5(doc, policy):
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
        report(doc, stream)
    return doc


# Was: report(doc)
# Now: report(doc, source)
def publish_6(doc, policy):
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
        report(doc, source)
    return doc


# Was: doc = reload(doc)
# Now: doc = reload(doc, rendered)
def publish_7(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
        doc = reload(doc, rendered)
    except OSError:
        report(doc)
    return doc


# Was: rendered = render(policy, source)
# Now: rendered = render(policy.pop(), source)
def publish_8(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy.pop(), source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# Was: rendered = render(policy, source)
# Now: rendered = render(policy, stream)
def publish_9(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, stream)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# Was: with unlock(parent(doc.path)):
# Now: with unlock(parent(doc.backup)):
def publish_10(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.backup)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# Was: with atomic_write(doc.path) as stream:
# Now: with atomic_write(doc.backup) as stream:
def publish_11(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.backup) as stream:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# Was: with atomic_write(doc.path) as stream:
# Now: with atomic_write(doc.path) as out:
def publish_12(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as out:
                stream.write(rendered)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# Was: stream.write(rendered)
# Now: stream.write(source)
def publish_13(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(source)
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc


# Now: saved = True
def publish_14(doc, policy):
    try:
        prepare(doc)
        with open(doc.path, encoding='utf8') as stream:
            source = stream.read()
        rendered = render(policy, source)
        with unlock(parent(doc.path)):
            with atomic_write(doc.path) as stream:
                stream.write(rendered)
                saved = True
        doc = reload(doc)
    except OSError:
        report(doc)
    return doc
