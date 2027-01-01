"""A check or log line on a private value belongs to the result.

Check updates to values from outside a range, and helpers that give nothing
back.
"""


def load(package):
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
    prepare()
    prepare()
    prepare()
    prepare()
    path = join(package.root, NAME)
    if not exists(path):
        raise Missing(NAME)
    content = read(path)
    title = parse(content)['title']
    return format_heading(title)
