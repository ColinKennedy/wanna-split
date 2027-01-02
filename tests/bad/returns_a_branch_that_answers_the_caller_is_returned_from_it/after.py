"""A branch that answers the caller is returned from it.

Ranges that finish the caller, and single statements that compute one value.
"""


def report(package, options):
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
    if options.failed:
        return _lines_25_28(package)
    package.refresh()
    return package.summary


# WS205
def _lines_25_28(package):
    problems = find_problems(package)
    lines = [describe(problem) for problem in problems]
    text = '\n'.join(lines)
    return Report(problems, lines, text)
