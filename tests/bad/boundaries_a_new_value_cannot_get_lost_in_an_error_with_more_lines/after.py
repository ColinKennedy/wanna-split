"""A new value cannot get lost in an error.

Check the candidate boundaries before the planner ranks or rejects them.

A helper that raises cannot give the handler the new position.

When the handler leaves without reading it, the same block can move.
"""


def scan(text, pos, words, error):
    pos = _lines_12_19(pos, text)
    return words, pos


def _lines_12_19(pos, text):
    try:
        start = text.index('start of the word', pos)  # split
        stop = text.index('end of the word', start)
        pos += stop - start + len(text[start:stop].strip().lower())
        check_the_spelling_of_this_word(text[start:stop].strip().lower())  # split
    except ValueError:
        report_the_position(pos)
        raise
    return pos


def scan_2(text, pos, words, error):
    pos = _lines_24_31(pos, text)
    return words, pos


def _lines_24_31(pos, text):
    try:
        start = text.index('start of the word', pos)
        stop = text.index('end of the word', start)  # split
        pos += stop - start + len(text[start:stop].strip().lower())
        check_the_spelling_of_this_word(text[start:stop].strip().lower())  # split
    except ValueError:
        report_the_position(pos)
        raise
    return pos


def scan_3(text, pos, words, error):
    pos = _lines_36_43(pos, text)
    return words, pos


def _lines_36_43(pos, text):
    try:
        start = text.index('start of the word', pos)
        stop = text.index('end of the word', start)
        pos += stop - start + len(text[start:stop].strip().lower())  # split
        check_the_spelling_of_this_word(text[start:stop].strip().lower())  # split
    except ValueError:
        report_the_position(pos)
        raise
    return pos
