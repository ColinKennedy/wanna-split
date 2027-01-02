"""A first match can read an explicit parameter in its filter."""


def choose(menu, minimum):
    section = menu.active
    items = section.items
    selected = next((item for item in items if item.visible if item.score > minimum), 0)
    return show(selected)
