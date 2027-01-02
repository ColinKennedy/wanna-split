"""Two passes share the same private series.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``catalog`` in
bad/products_two_passes_share_the_same_private_series.
"""


# Was: heading = normalize(title)
# Now: pairs = read(title)
# Now: heading = normalize(pairs)
def catalog(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    text = _lines_17_21(pairs)
    pairs = read(title)
    heading = normalize(pairs)
    return heading + text, by_key


# WS201
def _lines_17_21(pairs):
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return text
