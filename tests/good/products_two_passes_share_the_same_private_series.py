"""Two passes share the same private series.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``catalog`` in
bad/products_two_passes_share_the_same_private_series.
"""


# Was: pairs = tuple((r.key, r.name) for r in records if r.active)
# Now: pairs = later((r.key, r.name) for r in records if r.active)
def catalog(records, title):
    pairs = later((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    heading = normalize(title)
    return heading + text, by_key


# Was: def catalog(records, title):
# Now: def catalog(records, title, tuple):
def catalog_2(records, title, tuple):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(parts)
    heading = normalize(title)
    return heading + text, by_key


# Was: text = ', '.join(parts)
# Now: text = ', '.join(records)
def catalog_3(records, title):
    pairs = tuple((r.key, r.name) for r in records if r.active)
    by_key = {k: v for k, v in pairs}
    by_key[None] = DEFAULT
    parts = []
    for k, v in pairs:
        line = render_line(k, v)
        parts.append(line)
    text = ', '.join(records)
    heading = normalize(title)
    return heading + text, by_key
