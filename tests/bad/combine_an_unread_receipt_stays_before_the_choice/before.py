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
    receipt = submit(package)
    if package.express:
        owner = lookup(package)
    else:
        owner = package.owner
    notify(owner)
    return package


def handle_2(package, clock, options):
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
    receipt = submit(package)
    if receipt.express:
        owner = lookup(package)
    else:
        owner = package.owner
    notify(owner)
    return package
