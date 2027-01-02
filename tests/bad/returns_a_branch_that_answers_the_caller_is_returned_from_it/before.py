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
        problems = find_problems(package)
        lines = [describe(problem) for problem in problems]
        text = '\n'.join(lines)
        return Report(problems, lines, text)
    package.refresh()
    return package.summary
