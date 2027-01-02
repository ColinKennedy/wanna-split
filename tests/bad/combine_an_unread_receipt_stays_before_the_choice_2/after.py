"""An unread receipt stays before the choice.

Which suggestion wins: a recognized operation, evidence or a mere shape.

The receipt now determines which owner to notify.
"""


def handle(package, clock, options):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    owner = _lines_22_26(package)
    notify(owner)
    return package


# WS201
def _lines_22_26(package):
    receipt = submit(package)
    if receipt.express:
        owner = lookup(package)
    else:
        owner = package.owner
    return owner
