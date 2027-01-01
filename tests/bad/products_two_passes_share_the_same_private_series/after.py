"""Two passes share the same private series.

Related products earn a shared boundary through their data dependencies.
"""


def catalog(records, title):
    text, by_key = _lines_8_15(records)
    heading = normalize(title)
    return heading + text, by_key


# WS213
def _lines_8_15(records):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return (text, by_key)


# Was: pairs = tuple((r.key, r.name) for r in records if r.active)
# Now: pairs = [(r.key, r.name) for r in records if r.active]
def catalog_2(records, title):
    text, by_key = _lines_23_30(records)
    heading = normalize(title)
    return heading + text, by_key


# WS213
def _lines_23_30(records):
    pairs = [(r.key, r.name) for r in records if r.active]
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return (text, by_key)


# Was: for k, v in pairs:
# Now: for k, v in records:
def catalog_3(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_41_45(records)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_41_45(records):
    parts = []
    for k, v in records:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return text


# Was: by_key = {k: v for k, v in pairs}
# Now: by_key = {k: v for k, v in records}
def catalog_4(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in records}
    by_key[None] = DEFAULT
    text = _lines_56_60(pairs)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_56_60(pairs):
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return text


# Was: by_key = {k: v for k, v in pairs}
# Now: by_key = {DEFAULT: v for k, v in pairs}
def catalog_5(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {DEFAULT: v for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_71_75(pairs)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_71_75(pairs):
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return text


# Was: by_key = {k: v for k, v in pairs}
# Now: by_key = {k: records.pop() for k, v in pairs}
def catalog_6(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: records.pop() for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_86_90(pairs)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_86_90(pairs):
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return text


# Was: by_key[None] = DEFAULT
# Now: by_key[None] = records.pop()
def catalog_7(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = records.pop()
    text = _lines_101_105(pairs)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_101_105(pairs):
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return text


# Was: line = render_line(k, v)
# Now: line = render_line(records.pop())
def catalog_8(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_116_120(pairs, records)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_116_120(pairs, records):
    parts = []
    for k, v in pairs:
        line = render_line(records.pop())
        parts.append(line)
    text = ', '.join(parts)
    return text


# Was: parts.append(line)
# Now: parts.append(DEFAULT)
def catalog_9(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_131_135(pairs)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_131_135(pairs):
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(DEFAULT)
    text = ', '.join(parts)
    return text


# Was: heading = normalize(title)
# Now: pairs = read(title)
# Now: heading = normalize(pairs)
def catalog_10(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_147_151(pairs)
    pairs = read(title)
    heading = normalize(pairs)
    return heading + text, by_key


# WS201
def _lines_147_151(pairs):
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return text
