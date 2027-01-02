"""The last conversion keeps its precondition and repeated fallback.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``parse`` in
bad/branch_operations_the_last_conversion_keeps_its_precondition_and_repeated_fallback.
"""


# Was: if ":" in text:
# Now: if ":" in text:  # check
# Now: notify(text)
def parse(text, convert, accept, reject):
    try:
        number = convert(text)
    except Invalid:
        try:
            number = approximate(text)
        except Invalid:
            if ":" in text:  # check
                notify(text)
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
        else:
            return rounded(number)
    else:
        return accept(number)
