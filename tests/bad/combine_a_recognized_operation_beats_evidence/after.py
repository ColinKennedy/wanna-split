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


def handle_2(package, clock, options):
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
        return _lines_43_46(package)
    check_timezone(clock)
    hour, minute = unpack(options.time)
    clock.hour = hour
    clock.minute = minute
    elapsed = hour * 60 + minute
    return package.summary


# WS205
def _lines_43_46(package):
    problems = find_problems(package)
    lines = [describe(problem) for problem in problems]
    text = '-'.join(lines)
    return Report(problems, lines, text)
