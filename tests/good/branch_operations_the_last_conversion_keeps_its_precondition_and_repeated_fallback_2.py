"""The last conversion keeps its precondition and repeated fallback.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``parse`` in
bad/branch_operations_the_last_conversion_keeps_its_precondition_and_repeated_fallback.
"""


# Was: return reject(text)
# Now: return reject(number)
def parse(text, convert, accept, reject):
    try:
        number = convert(text)
    except Invalid:
        try:
            number = approximate(text)
        except Invalid:
            if ":" in text:
                split = text.index(":")
                try:
                    radix = convert(text[:split])
                    number = convert(text[split + 1:], radix)
                except BadNumber:
                    return reject(number)
                else:
                    return accept(number)
            else:
                return reject(text)
        else:
            return rounded(number)
    else:
        return accept(number)
