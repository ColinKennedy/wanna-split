"""A bare return or the end of the function is not an answer.

Ranges that finish the caller, and single statements that compute one value.

``Was`` compares with ``report`` in
bad/returns_a_branch_that_answers_the_caller_is_returned_from_it.
"""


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
