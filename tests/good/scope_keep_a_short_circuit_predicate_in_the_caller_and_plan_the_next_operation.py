"""Keep a short circuit predicate in the caller and plan the next operation."""


def select(item, rules, any):
    if any(policy.matches(item, rule) for rule in rules):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)


def select_2(item, rules):
    if later(policy.matches(item, rule) for rule in rules):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)


def select_3(item, rules):
    if any(policy.matches((last := item), rule) for rule in rules):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)


def select_4(item, rules):
    if any(policy.matches(item.pop(), rule) for rule in rules):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)


def select_5(item, rules):
    if any(policy.matches((x for x in item), rule) for rule in rules):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)


def select_6(item, rules):
    if any(policy.matches(item, rule) for rule in rules if rule):
        return None
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return display(label)
