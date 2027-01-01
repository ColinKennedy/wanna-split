"""Two passes share the same private series.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``catalog`` in
bad/products_two_passes_share_the_same_private_series.
"""


# Was: pairs = tuple((r.key, r.name) for r in records if r.active)
# Now: pairs = [(r.key, r.name) for r in records if r.active]
def catalog(records, title):
    text, by_key = _lines_13_20(records)
    heading = normalize(title)
    return heading + text, by_key


# WS213
def _lines_13_20(records):
    pairs = [(r.key, r.name) for r in records if r.active]
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    return (text, by_key)
