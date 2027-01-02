"""Reject suppressible reads escaping state and unrelated writes.

A manager may suppress an exception even when its name gives no hint.

``Was`` compares with ``publish`` in
bad/contexts_move_both_file_contexts_and_keep_the_reload_and_handler_in_the_caller.
"""


# Was: with open(doc.path, encoding='utf8') as stream:
# Now: with maybe_open(doc.path, encoding='utf8') as stream:
def publish(doc, policy):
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
