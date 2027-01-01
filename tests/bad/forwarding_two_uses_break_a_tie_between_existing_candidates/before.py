"""Two uses break a tie between existing candidates.

Identify validation that belongs to a computed result, even without a private
local.
"""


def label(record):
    raw = record.name
    pieces = raw.split()
    text = ' '.join(pieces)
    if record.uppercase:
        text = text.upper()
    return emit(text)


# Was: return emit(text)
# Now: return emit(text, record)
def label_2(record):
    raw = record.name
    pieces = raw.split()
    text = ' '.join(pieces)
    if record.uppercase:
        text = text.upper()
    return emit(text, record)
