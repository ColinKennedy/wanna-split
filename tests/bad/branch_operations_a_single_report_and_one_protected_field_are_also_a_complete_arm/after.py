"""A single report and one protected field are also a complete arm.

Leave selection in the caller, including enclosing loops and handlers.
"""


def rename(store, title):
    if title:
        _lines_9_16(store, title)
    return store.current()


# WS209, changes store
def _lines_12_16(store, title):
    tree = store.load()
    node = tree.child()
    if "title" in node:
        node["title"] = title
    store.save(tree)


# WS209, changes store
def _lines_9_16(store, title):
    title = store.normalize(title)
    store.show(title)
    if store.writable:
        _lines_12_16(store, title)
