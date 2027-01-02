"""Keep a short circuit predicate in the caller and plan the next operation."""


def select(item, rules):
    if any(policy.matches(item, rule) for rule in rules if rule):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)
