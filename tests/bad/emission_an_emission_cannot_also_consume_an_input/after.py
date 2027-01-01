"""An emission cannot also consume an input.

A repeated write sequence belongs with the branch preparing its value.

``Was`` compares with ``emit`` in
bad/emission_emit_the_selected_value_and_the_continuation_with_distinct_interfaces.
"""


# Was: payload = replace(symbol)
# Now: payload = replace(symbol.pop())
def emit(out, items, cursor):
    for i, symbol in enumerate(items):
        if needs_escape(symbol):
            if symbol in known:
                payload = replace(symbol.pop())
            elif symbol > 0:
                payload = long_form(symbol)
            else:
                payload = short_form(symbol)
            out.total += size(payload)
            if out.codec:
                payload = pack(out.codec, payload)
            out.write(payload)
            cursor = i + 1
        if should_wrap(cursor, i):
            cursor = _lines_27_41(cursor, i, items, out)
    return cursor


# WS209, changes out
def _lines_27_41(cursor, i, items, out):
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


# Was: payload = items[cursor:i]
# Now: payload = items.pop(cursor)
def emit_2(out, items, cursor):
    for i, symbol in enumerate(items):
        if needs_escape(symbol):
            _lines_50_59(out, symbol)
            cursor = i + 1
        if should_wrap(cursor, i):
            payload = items.pop(cursor)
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


# WS209, changes out
def _lines_50_59(out, symbol):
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
