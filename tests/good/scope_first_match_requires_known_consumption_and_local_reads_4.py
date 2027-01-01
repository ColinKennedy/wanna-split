"""First match requires known consumption and local reads."""


def select(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, reverse=True) if lab.casefold() == wanted), None)
    return show(selected)
