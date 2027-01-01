"""Two uses break a tie between existing candidates.

Identify validation that belongs to a computed result, even without a private
local.
"""


def label(record):
    text = _lines_9_13(record)
    return emit(text)


# WS201
def _lines_9_13(record):
    raw = record.name
    pieces = raw.split()
    text = ' '.join(pieces)
    if record.uppercase:
        text = text.upper()
    return text


# Was: return emit(text)
# Now: return emit(text, record)
def label_2(record):
    text = _lines_20_22(record)
    if record.uppercase:
        text = text.upper()
    return emit(text, record)


# WS201
def _lines_20_22(record):
    raw = record.name
    pieces = raw.split()
    text = ' '.join(pieces)
    return text
