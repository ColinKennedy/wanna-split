"""Setup must reach the result without reading an unrelated local.

The caller can forget how a local collection or prepared call was built.

``Was`` compares with ``render`` in
bad/private_setup_keep_private_setup_and_observation_with_the_receiver.
"""


# Was: output = painter.render(options)
# Now: output = painter.render()
def render_4(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    setup.install(painter)
    output = painter.render_4()
    publish(output)
