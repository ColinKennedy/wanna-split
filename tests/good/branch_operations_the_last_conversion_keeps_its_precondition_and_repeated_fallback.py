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


# Was: return reject(text)
# Now: return other(text)
def parse_2(text, convert, accept, reject):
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
                    return other(text)
                else:
                    return accept(number)
            else:
                return reject(text)
        else:
            return rounded(number)
    else:
        return accept(number)


# Was: return accept(number)
# Now: return accept(radix)
def parse_3(text, convert, accept, reject):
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
                    return reject(text)
                else:
                    return accept(radix)
            else:
                return reject(text)
        else:
            return rounded(number)
    else:
        return accept(number)


# Was: return accept(number)
# Now: accept(number)
def parse_4(text, convert, accept, reject):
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
                    return reject(text)
                else:
                    accept(number)
            else:
                return reject(text)
        else:
            return rounded(number)
    else:
        return accept(number)


# Was: radix = convert(text[:split])
# Now: radix = convert(text)
def parse_5(text, convert, accept, reject):
    try:
        number = convert(text)
    except Invalid:
        try:
            number = approximate(text)
        except Invalid:
            if ":" in text:
                split = text.index(":")
                try:
                    radix = convert(text)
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


# Was: except BadNumber:
# Now: except BadNumber as error:
def parse_6(text, convert, accept, reject):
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
                except BadNumber as error:
                    return reject(text)
                else:
                    return accept(number)
            else:
                return reject(text)
        else:
            return rounded(number)
    else:
        return accept(number)


# Was: if ":" in text:
# Now: if ":" in text:  # check
# Now: notify(text)
def parse_7(text, convert, accept, reject):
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
