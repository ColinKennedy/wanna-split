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
