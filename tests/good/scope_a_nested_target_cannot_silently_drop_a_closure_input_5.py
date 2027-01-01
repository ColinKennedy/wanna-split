"""A nested target cannot silently drop a closure input.

``Was`` compares with ``factory`` in
good/scope_a_nested_target_cannot_silently_drop_a_closure_input.py.
"""


# Was: def factory(prefix):
# Was: title = prefix + str(widest)
# Now: def factory(max):
# Now: title = str(widest)
def factory_5(max):
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = str(widest)
        return emit(title)
    return render
