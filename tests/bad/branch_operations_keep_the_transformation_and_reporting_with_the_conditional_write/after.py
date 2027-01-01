"""Keep the transformation and reporting with the conditional write.

Leave selection in the caller, including enclosing loops and handlers.
"""


def update(editor):
    item = editor.selected()
    if item:
        _lines_10_23(editor, item)
    else:
        editor.show_current()
    return 0


# WS208
def _lines_16_23(editor, item):
    record = editor.store.load()
    header = record.section("header")
    if "label" in header:
        header["label"] = item.text
    body = record.section("body").first()
    if "name" in body:
        body["name"] = item.name
    editor.store.commit(record)


# WS208
def _lines_10_23(editor, item):
    item = editor.format(item)
    if editor.verbose():
        editor.report(item.title)
    else:
        editor.report(item)
    if not editor.preview():
        _lines_16_23(editor, item)
