"""A single report and one protected field are also a complete arm.

Leave selection in the caller, including enclosing loops and handlers.
"""


def rename(store, title):
    if title:
        title = store.normalize(title)
        store.show(title)
        if store.writable:
            tree = store.load()
            node = tree.child()
            if "title" in node:
                node["title"] = title
            store.save(tree)
    return store.current()
