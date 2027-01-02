"""An error stays with the handler right around it.

Which suggestion wins: a recognized operation, evidence or a mere shape.

The helper can hold both, but not the error alone.

``Was`` compares with ``handle`` in
bad/combine_an_error_stays_with_the_handler_right_around_it.
"""


# Was: except Missing:
# Now: except (KeyError, Missing):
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
    title = _lines_24_32(package)
    return check(title)


# WS201
def _lines_24_32(package):
    try:
        path = package.path
        document = parse(path)
        table = document.table
        if not table:
            raise Missing(package)
        title = table.title.strip()
    except (KeyError, Missing):
        title = package.name
    return title
