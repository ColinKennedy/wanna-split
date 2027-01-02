"""The rest of a function stays in the caller.

Ranges that finish the caller, and single statements that compute one value.
"""


def report(package):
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
    package.refresh()
    audit(package)
    text = _lines_27_29(package)
    return text.strip()


# WS201
def _lines_27_29(package):
    problems = find_problems(package)
    lines = [describe(problem) for problem in problems]
    text = '\n'.join(lines)
    return text
