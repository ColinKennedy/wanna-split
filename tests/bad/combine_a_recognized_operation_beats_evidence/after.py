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
        problems = find_problems(package)
        lines = [describe(problem) for problem in problems]
        text = '-'.join(lines)
        return Report(problems, lines, text)
    check_timezone(clock)
    _lines_25_28(clock, options)
    return package.summary


# WS208
def _lines_25_28(clock, options):
    hour, minute = unpack(options.time)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute
