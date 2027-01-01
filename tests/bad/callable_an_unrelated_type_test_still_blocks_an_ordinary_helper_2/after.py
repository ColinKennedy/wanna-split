"""An unrelated type test still blocks an ordinary helper.

``Was`` compares with ``transform`` in
bad/callable_an_unrelated_type_test_still_blocks_an_ordinary_helper.
"""


# Was: selected = test(parts)
# Now: selected = any(isinstance(piece, Node) for piece in parts)
def transform(parts):
    selected = any(isinstance(piece, Node) for piece in parts)
    label = _lines_12_14(parts)
    return render(selected, label)


# WS201
def _lines_12_14(parts):
    raw = parts.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
