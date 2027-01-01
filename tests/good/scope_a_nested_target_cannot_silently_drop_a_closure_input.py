"""A nested target cannot silently drop a closure input."""


def factory(prefix):
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = prefix + str(widest)
        return emit(title)
    return render


# Was: title = prefix + str(widest)
# Now: title = render(widest)
def factory_2(prefix):
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = render(widest)
        return emit(title)
    return render


# Was: def factory(prefix):
# Now: def factory():
# Now: import helpers as prefix
def factory_3():
    import helpers as prefix
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = prefix + str(widest)
        return emit(title)
    return render


# Was: def factory(prefix):
# Now: def factory():
# Now: prefix = label()
def factory_4():
    def render(rows):
        widths = [len(row) for row in rows]
        widest = max(width for width in widths)
        title = prefix + str(widest)
        return emit(title)
    prefix = label()
    return render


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
