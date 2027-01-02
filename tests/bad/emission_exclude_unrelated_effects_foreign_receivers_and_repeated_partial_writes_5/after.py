"""Exclude unrelated effects foreign receivers and repeated partial writes.

A repeated write sequence belongs with the branch preparing its value.

``Was`` compares with ``emit`` in
bad/emission_emit_the_selected_value_and_the_continuation_with_distinct_interfaces.
"""


# Was: payload = "!"
# Now: payload = side_effect()
def emit(out, items, cursor):
    for i, symbol in enumerate(items):
        if needs_escape(symbol):
            _lines_15_24(out, symbol)
            cursor = i + 1
        if should_wrap(cursor, i):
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
                payload = side_effect()
                out.total += size(payload)
                if out.codec:
                    payload = pack(out.codec, payload)
                out.write(payload)
    return cursor


# WS209, changes out
def _lines_15_24(out, symbol):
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
