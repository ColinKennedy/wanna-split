"""A possibly unbound local can move along with its binding.

Identify validation that belongs to a computed result, even without a private
local.

With no items, index is unbound. Its loop target and read still belong to the
same scope when both statements move.
"""


def after_marker(items):
    marker = _lines_12_15(items)
    return render(marker)


# WS201
def _lines_12_15(items):
    for index, row in enumerate(items):
        if row.startswith('*>'):
            break
    marker = index + 1
    return marker
