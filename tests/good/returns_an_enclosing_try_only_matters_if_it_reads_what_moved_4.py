"""An enclosing try only matters if it reads what moved.

Ranges that finish the caller, and single statements that compute one value.

``Was`` compares with ``load`` in
good/returns_an_enclosing_try_only_matters_if_it_reads_what_moved_3.py.
"""


# Was: finally:
# Now: except KeyError:
def load(path, options):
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
    title = path.name
    try:
        if options.fast:
            document = parse(path)
            title = document['title']
            label = title.strip()
            return label.upper()
        path.refresh()
    except KeyError:
        path.close(title)
    return path.name
