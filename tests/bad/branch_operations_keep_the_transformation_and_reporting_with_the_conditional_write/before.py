"""Keep the transformation and reporting with the conditional write.

Leave selection in the caller, including enclosing loops and handlers.
"""


def update(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(record)
    else:
        editor.show_current()
    return 0


# Was: return 0
# Now: return item
def update_2(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(record)
    else:
        editor.show_current()
    return item


# Was: editor.store.commit(record)
# Now: editor.backup.commit(record)
def update_3(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.backup.commit(record)
    else:
        editor.show_current()
    return 0


# Was: editor.store.commit(record)
# Now: editor.store.commit(header)
def update_4(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(header)
    else:
        editor.show_current()
    return 0


# Was: header["label"] = item.text
# Now: header["unrelated"] = item.text
def update_5(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["unrelated"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(record)
    else:
        editor.show_current()
    return 0


# Was: editor.report(item.title)
# Now: editor.report(editor.title)
def update_6(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(editor.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(record)
    else:
        editor.show_current()
    return 0


# Was: editor.report(item)
# Now: return item
def update_7(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            return item
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(record)
    else:
        editor.show_current()
    return 0


# Now: editor.notify()
def update_8(editor):
    item = editor.selected()
    if item:
        item = editor.format(item)
        if editor.verbose():
            editor.report(item.title)
        else:
            editor.report(item)
        if not editor.preview():
            record = editor.store.load()
            header = record.section("header")
            if "label" in header:
                header["label"] = item.text
            body = record.section("body").first()
            if "name" in body:
                body["name"] = item.name
            editor.store.commit(record)
        editor.notify()
    else:
        editor.show_current()
    return 0
