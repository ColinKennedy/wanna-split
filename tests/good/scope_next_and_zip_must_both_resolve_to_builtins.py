"""Next and zip must both resolve to builtins.

``Was`` compares with ``select`` in
bad/scope_a_first_match_can_keep_the_search_key_and_iterables_private.
"""


def factory(next):
    def select(menu, title):
        candidates = menu.items
        labels = [clean(item.text) for item in candidates]
        wanted = title.casefold()
        selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
        return show(selected)
    return select


# Was: def select(menu, title):
# Now: def select(menu, title, next):
def select(menu, title, next):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


# Now: next = custom
def select_2(menu, title):
    next = custom
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def factory_2(zip):
    def select(menu, title):
        candidates = menu.items
        labels = [clean(item.text) for item in candidates]
        wanted = title.casefold()
        selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
        return show(selected)
    return select


# Was: def select(menu, title):
# Now: def select(menu, title, zip):
def select_3(menu, title, zip):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


# Now: zip = custom
def select_4(menu, title):
    zip = custom
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)
