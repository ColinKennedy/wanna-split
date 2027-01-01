"""Keep private setup and observation with the receiver.

The caller can forget how a local collection or prepared call was built.
"""


def render(job):
    check(job)
    output = _lines_9_13(job)
    publish(output)


# WS201
def _lines_9_13(job):
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    setup.install(painter)
    output = painter.render(options)
    return output
