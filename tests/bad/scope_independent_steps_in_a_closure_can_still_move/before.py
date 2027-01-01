"""Independent steps in a closure can still move.

``Was`` compares with ``factory`` in
good/scope_a_nested_target_cannot_silently_drop_a_closure_input.py.
"""


# Was: title = prefix + str(widest)
# Was: return emit(title)
# Now: title = str(widest)
# Now: return emit(prefix, title)
def factory(prefix):
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = str(widest)
        return emit(prefix, title)
    return render


# Was: def render(rows):
# Now: def render(rows, prefix):
def factory_2(prefix):
    def render(rows, prefix):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = prefix + str(widest)
        return emit(title)
    return render
