"""A callback keeps a binding assigned by its sibling.

Which suggestion wins: a recognized operation, evidence or a mere shape.

The annotation binds settings in the enclosing function. Only the sibling
writes it, so the outer trace has no assignment to record.

``Was`` compares with ``make_callbacks`` in
good/combine_a_callback_keeps_a_binding_assigned_by_its_sibling_2.py.
"""


# Was: def publish():
# Now: def publish(settings):
def make_callbacks():
    settings: Settings

    def configure(new_settings):
        nonlocal settings
        settings = new_settings

    def _lines_34_36(settings):
        raw = settings.name
        clean = raw.strip()
        label = clean.lower()
        return label

    def publish(settings):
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
        label = _lines_34_36(settings)
        save(label)
    return (configure, publish)
