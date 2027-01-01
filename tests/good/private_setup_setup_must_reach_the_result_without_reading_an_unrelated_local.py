"""Setup must reach the result without reading an unrelated local.

The caller can forget how a local collection or prepared call was built.

``Was`` compares with ``render`` in
bad/private_setup_keep_private_setup_and_observation_with_the_receiver.
"""


# Was: setup.install(painter)
# Now: job.install(painter)
def render(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    job.install(painter)
    output = painter.render(options)
    publish(output)


# Was: setup.install(painter)
# Now: setup.install(options)
def render_2(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    setup.install(options)
    output = painter.render_2(options)
    publish(output)


# Was: audit.trace('options', options)
# Now: audit.trace(job, options)
def render_3(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace(job, options)
    painter = Painter()
    setup.install(painter)
    output = painter.render_3(options)
    publish(output)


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


# Was: setup.install(painter)
# Now: flush()
def render_5(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    flush()
    output = painter.render_5(options)
    publish(output)


# Was: publish(output)
# Now: publish(output, painter)
def render_6(job):
    check(job)
    options = [job.width, job.layout]
    audit.trace('options', options)
    painter = Painter()
    setup.install(painter)
    output = painter.render_6(options)
    publish(output, painter)
