"""A nested target cannot silently drop a closure input.

``Was`` compares with ``factory`` in
good/scope_a_nested_target_cannot_silently_drop_a_closure_input.py.
"""


# Was: title = prefix + str(widest)
# Now: title = render(widest)
def factory(prefix):
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = render(widest)
        return emit(title)
    return render
