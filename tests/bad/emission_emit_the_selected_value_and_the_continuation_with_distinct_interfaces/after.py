"""Emit the selected value and the continuation with distinct interfaces.

A repeated write sequence belongs with the branch preparing its value.

A scratch spelling used by both branches has not disappeared in either alone.
"""


def emit(out, items, cursor):
    for i, symbol in enumerate(items):
        if needs_escape(symbol):
            _lines_12_21(out, symbol)
            cursor = i + 1
        if should_wrap(cursor, i):
            cursor = _lines_24_38(cursor, i, items, out)
    return cursor


# WS209, changes out
def _lines_12_21(out, symbol):
    if symbol in known:
        payload = replace(symbol)
    elif symbol > 0:
        payload = long_form(symbol)
    else:
        payload = short_form(symbol)
    out.total += size(payload)
    if out.codec:
        payload = pack(out.codec, payload)
    out.write(payload)


# WS209, changes out
def _lines_24_38(cursor, i, items, out):
    payload = items[cursor:i]
    if cursor < i:
        cursor = i
    out.total += size(payload)
    if out.codec:
        payload = pack(out.codec, payload)
    out.write(payload)
    out.indent()
    out.fresh = True
    if items[cursor] == " ":
        payload = "!"
        out.total += size(payload)
        if out.codec:
            payload = pack(out.codec, payload)
        out.write(payload)
    return cursor
