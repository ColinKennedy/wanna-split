"""A bare return or the end of the function is not an answer.

Ranges that finish the caller, and single statements that compute one value.

``Was`` compares with ``report`` in
bad/returns_a_branch_that_answers_the_caller_is_returned_from_it.
"""


# Was: return Report(problems, lines, text)
# Now: return None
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
        return None
    package.refresh()
    return package.summary


def show(package, options):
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
    if options.failed:
        problems = find_problems(package)
        text = describe(problems)
        if options.quiet:
            return
        emit(text)
