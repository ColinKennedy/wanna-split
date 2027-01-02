"""Two uses break a tie between existing candidates.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``label`` in
bad/forwarding_two_uses_break_a_tie_between_existing_candidates.
"""


# Was: return emit(text)
# Now: return emit(text, record)
def label(record):
    text = _lines_14_16(record)
    if record.uppercase:
        text = text.upper()
    return emit(text, record)


# WS201
def _lines_14_16(record):
    raw = record.name
    pieces = raw.split()
    text = ' '.join(pieces)
    return text
