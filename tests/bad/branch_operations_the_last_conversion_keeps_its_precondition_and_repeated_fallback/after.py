"""The last conversion keeps its precondition and repeated fallback.

Leave selection in the caller, including enclosing loops and handlers.
"""


def parse(text, convert, accept, reject):
    try:
        number = convert(text)
    except Invalid:
        try:
            number = approximate(text)
        except Invalid:
            return _lines_14_24(text, accept, convert, reject)
        else:
            return rounded(number)
    else:
        return accept(number)


# WS205
def _lines_14_24(text, accept, convert, reject):
    if ":" in text:
        split = text.index(":")
        try:
            radix = convert(text[:split])
            number = convert(text[split + 1:], radix)
        except BadNumber:
            return reject(text)
        else:
            return accept(number)
    else:
        return reject(text)
