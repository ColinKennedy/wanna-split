"""A recognized operation beats evidence.

Which suggestion wins: a recognized operation, evidence or a mere shape.

One value now goes elsewhere, so nobody recognizes the update.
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
    if options.failed:
        return _lines_20_23(package)
    check_timezone(clock)
    hour, minute = unpack(options.time)
    clock.hour = hour
    clock.minute = minute
    elapsed = hour * 60 + minute
    return package.summary


# WS205
def _lines_20_23(package):
    problems = find_problems(package)
    lines = [describe(problem) for problem in problems]
    text = '-'.join(lines)
    return Report(problems, lines, text)
