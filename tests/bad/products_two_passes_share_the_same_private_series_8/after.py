"""Two passes share the same private series.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``catalog`` in
bad/products_two_passes_share_the_same_private_series.
"""


# Was: line = render_line(k, v)
# Now: line = render_line(records.pop())
def catalog(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_16_20(pairs, records)
    heading = normalize(title)
    return heading + text, by_key


# WS201
def _lines_16_20(pairs, records):
    parts = []
    for k, v in pairs:
        line = render_line(records.pop())
        parts.append(line)
    text = ', '.join(parts)
    return text
