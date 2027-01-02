"""A plain default comes along with the branches that replace it.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

Nothing reads this value either, but it is not a plain default.

``Was`` compares with ``assign`` in
bad/caller_rules_a_plain_default_comes_along_with_the_branches_that_replace_it.
"""


# Was: owner = None
# Now: owner = package.owner
def assign(package, options):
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
    prepare()
    owner = package.owner
    owner = _lines_31_37(options, package)
    save(package, owner)
    return check(owner)


# WS201
def _lines_31_37(options, package):
    if options.fast:
        path = package.path
        document = parse(path)
        owner = document.owner
    else:
        table = scan(package)
        owner = table.owner
    return owner
