"""Keep the transformation and reporting with the conditional write.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``update`` in
bad/branch_operations_keep_the_transformation_and_reporting_with_the_conditional_write.
"""


# Was: header["label"] = item.text
# Now: header["unrelated"] = item.text
def update(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = _lines_21_27(editor, item)
            editor.store.commit(record)
    else:
        editor.show_current()
    return 0


# WS201
def _lines_21_27(editor, item):
    record = editor.store.load()
    header = record.section("header")
    if "label" in header:
        header["unrelated"] = item.text
    body = record.section("body").first()
    if "name" in body:
        body["name"] = item.name
    return record
