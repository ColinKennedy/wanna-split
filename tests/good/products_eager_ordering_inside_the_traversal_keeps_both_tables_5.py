"""Eager ordering inside the traversal keeps both tables.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``rank`` in
bad/products_eager_ordering_inside_the_traversal_keeps_both_tables.
"""


# Was: scores = sorted(((ranks[item], item) for item in group), reverse=True)
# Now: scores = sorted(((records.pop(item), item) for item in group), reverse=True)
def rank(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((records.pop(item), item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None
