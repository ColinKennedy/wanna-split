"""An error stays with the handler right around it.

Which suggestion wins: a recognized operation, evidence or a mere shape.

The helper can hold both, but not the error alone.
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
    title = _lines_19_27(package)
    return check(title)


# WS201
def _lines_19_27(package):
    try:
        path = package.path
        document = parse(path)
        table = document.table
        if not table:
            raise Missing(package)
        title = table.title.strip()
    except Missing:
        title = package.name
    return title
