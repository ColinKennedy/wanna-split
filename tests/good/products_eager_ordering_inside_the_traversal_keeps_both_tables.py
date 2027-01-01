"""Eager ordering inside the traversal keeps both tables.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``rank`` in
bad/products_eager_ordering_inside_the_traversal_keeps_both_tables.
"""


# Was: def rank(source, key):
# Now: def rank(source, key, sorted):
def rank(source, key, sorted):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None


# Was: scores = sorted(((ranks[item], item) for item in group), reverse=True)
# Was: positions = sorted(score for score, _ in scores)
# Now: scores = schedule(((ranks[item], item) for item in group), reverse=True)
# Now: positions = schedule(score for score, _ in scores)
def rank_2(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = schedule(((ranks[item], item) for item in group), reverse=True)
        positions = schedule(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None


def rank_3(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted((((previous := ranks[item]), item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None


# Was: scores = sorted(((ranks[item], item) for item in group), reverse=True)
# Now: scores = sorted(((records.pop(item), item) for item in group), reverse=True)
def rank_4(source, key):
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


# Was: ranks[group] = len(positions)
# Now: ranks[group] = len(positions) + records.pop()
def rank_5(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions) + records.pop()
    if ranks[key]:
        return pick(order[key], records)
    return None


def rank_6(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted((((rank_6 for rank_6 in records), item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None


# Was: order = {}
# Now: order = records.existing
def rank_7(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = records.existing
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None


# Now: ledger[group] = scores
def rank_8(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        ledger[group] = scores
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None


# Now: group.append(scores)
def rank_9(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=True)
        positions = sorted(score for score, _ in scores)
        group.append(scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None


# Was: scores = sorted(((ranks[item], item) for item in group), reverse=True)
# Now: scores = sorted(((ranks[item], item) for item in group), reverse=records.pop())
def rank_10(source, key):
    records = fetch(source)
    ranks = {x: 0 for x in records}
    order = {}
    for group in records:
        scores = sorted(((ranks[item], item) for item in group), reverse=records.pop())
        positions = sorted(score for score, _ in scores)
        order[group] = scores
        ranks[group] = len(positions)
    if ranks[key]:
        return pick(order[key], records)
    return None
