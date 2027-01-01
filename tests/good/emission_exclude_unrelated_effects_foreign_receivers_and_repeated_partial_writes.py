"""Exclude unrelated effects foreign receivers and repeated partial writes.

A repeated write sequence belongs with the branch preparing its value.
"""


def emit(out, items, cursor):
    for i, symbol in enumerate(items):
        if needs_escape(symbol):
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
            cursor = i + 1
    return cursor
