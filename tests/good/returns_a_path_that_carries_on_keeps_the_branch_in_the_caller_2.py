"""A path that carries on keeps the branch in the caller.

Ranges that finish the caller, and single statements that compute one value.

The last statement can be skipped, so the caller would stop too early.

``Was`` compares with ``report`` in
bad/returns_a_branch_that_answers_the_caller_is_returned_from_it.
"""


# Was: prepare()
# Was: return Report(problems, lines, text)
# Now: if text:
# Now: return Report(problems, lines, text)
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
        problems = find_problems(package)
        lines = [describe(problem) for problem in problems]
        text = '\n'.join(lines)
        if text:
            return Report(problems, lines, text)
    package.refresh()
    return package.summary
