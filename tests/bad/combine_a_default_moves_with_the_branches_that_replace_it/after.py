"""A default moves with the branches that replace it.

Which suggestion wins: a recognized operation, evidence or a mere shape.
"""


def handle(package, clock, options):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    owner = None
    if options.fast:
        owner = _lines_17_19(package)
    elif options.slow:
        table = scan(package)
        owner = table.owner
    save(package, owner)
    return check(owner)


# WS201
def _lines_17_19(package):
    path = package.path
    document = parse(path)
    owner = document.owner
    return owner
