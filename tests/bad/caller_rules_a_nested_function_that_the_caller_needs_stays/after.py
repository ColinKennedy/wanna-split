"""A nested function that the caller needs stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

The same lines now give back the function.
"""


def read_names(settings, folder):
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
    names = _lines_28_32(folder, settings)
    settings.close()
    return names


# WS201
def _lines_28_32(folder, settings):
    raw = settings.pattern
    pattern = compile(raw.strip())
    def read(entry, pattern=pattern):
        return pattern.findall(entry)
    names = [read(entry) for entry in folder]
    return names
