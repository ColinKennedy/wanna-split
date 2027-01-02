"""Setup must reach the result without reading an unrelated local.

The caller can forget how a local collection or prepared call was built.

``Was`` compares with ``render`` in
bad/private_setup_keep_private_setup_and_observation_with_the_receiver.
"""


# Was: audit.trace('options', options)
# Now: audit.trace(job, options)
def render(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace(job, options)
    painter = Painter()
    setup.install(painter)
    output = painter.render(options)
    publish(output)
