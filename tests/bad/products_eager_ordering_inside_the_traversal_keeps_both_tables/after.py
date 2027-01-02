"""Eager ordering inside the traversal keeps both tables.

Related products earn a shared boundary through their data dependencies.
"""


def rank(source, key):
    records = fetch(source)
    order, ranks = _lines_9_15(records)
    if ranks[key]:
        return pick(order[key], records)
    return None


# WS213
def _lines_9_15(records):
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    return (order, ranks)
