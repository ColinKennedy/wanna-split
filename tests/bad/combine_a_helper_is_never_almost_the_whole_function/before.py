"""A helper is never almost the whole function.

Which suggestion wins: a recognized operation, evidence or a mere shape.
"""


def handle(package, clock, options):
    prepare()
    for entry in package.entries:
        path = entry.path
        root = path.parent
        if root.name in HIDDEN:
            continue
        marker = root / NAME
        marker.touch()
        size = len(marker.name)
        if size > LIMIT:
            report(marker)
            continue
        owner = root.owner()
        label = owner.title()
        show(marker, label)
        if label in KNOWN:
            count(label)
            save(marker)
            register(label)


def handle_2(package, clock, options):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    for entry in package.entries:
        path = entry.path
        root = path.parent
        if root.name in HIDDEN:
            continue
        marker = root / NAME
        marker.touch()
        size = len(marker.name)
        if size > LIMIT:
            report(marker)
            continue
        owner = root.owner()
        label = owner.title()
        show(marker, label)
        if label in KNOWN:
            count(label)
            save(marker)
            register(label)
