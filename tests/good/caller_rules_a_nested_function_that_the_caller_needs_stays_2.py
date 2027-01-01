"""A nested function that the caller needs stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

The same lines now give back the function.

``Was`` compares with ``read_names`` in
bad/caller_rules_a_nested_function_that_the_caller_needs_stays.
"""


# Was: return names
# Now: return read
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
    raw = settings.pattern
    pattern = compile(raw.strip())
    def read(entry, pattern=pattern):
        return pattern.findall(entry)
    names = [read(entry) for entry in folder]
    settings.close()
    return read
