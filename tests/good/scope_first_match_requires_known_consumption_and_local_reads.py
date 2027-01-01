"""First match requires known consumption and local reads."""


def select(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = search.next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_2(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in pair.zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_3(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=flag) if lab.casefold() == wanted), None)
    return show(selected)


def select_4(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, reverse=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_5(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, fetch(labels), strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_6(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, *labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_7(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), fallback())
    return show(selected)


def select_8(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next(((saved := c) for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_9(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next(((x for x in c) for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_10(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next(((c for () in candidates) for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_11(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c async for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_12(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c in candidates for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


def select_13(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted and external), None)
    return show(selected)


def select_14(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted and locals()), None)
    return show(selected)
