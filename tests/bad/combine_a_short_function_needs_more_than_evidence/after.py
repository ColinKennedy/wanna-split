"""A short function needs more than evidence.

Which suggestion wins: a recognized operation, evidence or a mere shape.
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
    if options.failed:
        return _lines_21_24(package)
    package.refresh()
    return package.summary


# WS205
def _lines_21_24(package):
    problems = find_problems(package)
    lines = [describe(problem) for problem in problems]
    text = '-'.join(lines)
    return Report(problems, lines, text)
