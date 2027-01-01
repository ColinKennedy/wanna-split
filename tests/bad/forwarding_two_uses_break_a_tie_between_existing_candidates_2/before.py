"""Two uses break a tie between existing candidates.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``label`` in
bad/forwarding_two_uses_break_a_tie_between_existing_candidates.
"""


# Was: return emit(text)
# Now: return emit(text, record)
def label(record):
    raw = record.name
    pieces = raw.split()
    text = ' '.join(pieces)
    if record.uppercase:
        text = text.upper()
    return emit(text, record)
