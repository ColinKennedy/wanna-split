"""Keep private setup and observation with the receiver.

The caller can forget how a local collection or prepared call was built.
"""


def render(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    setup.install(painter)
    output = painter.render(options)
    publish(output)
