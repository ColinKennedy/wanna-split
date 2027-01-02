"""A bare return or the end of the function is not an answer.

Ranges that finish the caller, and single statements that compute one value.

``Was`` compares with ``report`` in
bad/returns_a_branch_that_answers_the_caller_is_returned_from_it.
"""


# Was: prepare()
# Was: return Report(problems, lines, text)
# Now: emit(text)
# Now: return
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
    if options.failed:
        text = _lines_31_33(package)
        emit(text)
        return
    package.refresh()
    return package.summary


# WS201
def _lines_31_33(package):
    problems = find_problems(package)
    lines = [describe(problem) for problem in problems]
    text = '\n'.join(lines)
    return text
