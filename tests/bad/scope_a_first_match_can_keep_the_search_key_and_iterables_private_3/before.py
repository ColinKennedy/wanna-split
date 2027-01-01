"""A first match can keep the search key and iterables private."""


def select(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels) if lab.casefold() == wanted), None)
    return show(selected)
