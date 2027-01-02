"""One prepared value supplies a loop of private writers.

A manager may suppress an exception even when its name gives no hint.
"""


def publish(paths, title):
    prepare(paths)
    template = format_banner(title)
    for path in paths:
        with open_output(path) as output:
            output.write(template)
    notify(paths)
