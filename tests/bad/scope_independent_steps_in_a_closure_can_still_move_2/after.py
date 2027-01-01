"""Independent steps in a closure can still move.

``Was`` compares with ``factory`` in
good/scope_a_nested_target_cannot_silently_drop_a_closure_input.py.
"""


# Was: def render(rows):
# Now: def render(rows, prefix):
def factory(prefix):

    def _lines_12_14(prefix, rows):
        widths = [len(row) for row in rows]
        widest = max((width for width in widths))
        title = prefix + str(widest)
        return title

    def render(rows, prefix):
        title = _lines_12_14(prefix, rows)
        return emit(title)
    return render
