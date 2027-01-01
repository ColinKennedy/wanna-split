"""Exclude unrelated effects foreign receivers and repeated partial writes.

A repeated write sequence belongs with the branch preparing its value.

``Was`` compares with ``emit`` in
bad/emission_emit_the_selected_value_and_the_continuation_with_distinct_interfaces.
"""


# Was: out.indent()
# Now: audit(items)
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
        if should_wrap(cursor, i):
            payload = items[cursor:i]
            if cursor < i:
                cursor = i
            out.total += size(payload)
            if out.codec:
                payload = pack(out.codec, payload)
            out.write(payload)
            audit(items)
            out.fresh = True
            if items[cursor] == " ":
                payload = "!"
                out.total += size(payload)
                if out.codec:
                    payload = pack(out.codec, payload)
                out.write(payload)
    return cursor


# Was: out.fresh = True
# Now: out.fresh = other()
def emit_2(out, items, cursor):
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
        if should_wrap(cursor, i):
            payload = items[cursor:i]
            if cursor < i:
                cursor = i
            out.total += size(payload)
            if out.codec:
                payload = pack(out.codec, payload)
            out.write(payload)
            out.indent()
            out.fresh = other()
            if items[cursor] == " ":
                payload = "!"
                out.total += size(payload)
                if out.codec:
                    payload = pack(out.codec, payload)
                out.write(payload)
    return cursor


# Was: out.write(payload)
# Now: other.write(payload)
def emit_3(out, items, cursor):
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
                payload = "!"
                out.total += size(payload)
                if out.codec:
                    payload = pack(out.codec, payload)
                other.write(payload)
    return cursor


# Was: cursor = i
# Now: cursor = increment(i)
def emit_4(out, items, cursor):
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
        if should_wrap(cursor, i):
            payload = items[cursor:i]
            if cursor < i:
                cursor = increment(i)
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


# Was: payload = "!"
# Now: payload = side_effect()
def emit_5(out, items, cursor):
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


# Was: payload = items[cursor:i]
# Now: payload = items[:i]
def emit_6(out, items, cursor):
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
        if should_wrap(cursor, i):
            payload = items[:i]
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
