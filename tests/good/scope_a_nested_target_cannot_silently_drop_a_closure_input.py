"""A nested target cannot silently drop a closure input."""


def factory(prefix):
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = prefix + str(widest)
        return emit(title)
    return render
