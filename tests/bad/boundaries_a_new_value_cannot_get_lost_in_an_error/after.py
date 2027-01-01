"""A new value cannot get lost in an error.

Check the candidate boundaries before the planner ranks or rejects them.

A helper that raises cannot give the handler the new position.

When the handler leaves without reading it, the same block can move.

``Was`` compares with ``scan`` in
bad/boundaries_a_new_value_cannot_get_lost_in_an_error_with_more_lines.
"""


# Was: report_the_position(pos)
# Was: raise
# Now: return SpellingError(text)
def scan(text, pos, words, error):
    try:
        pos = _lines_19_22(pos, text)
    except ValueError:
        return SpellingError(text)
    return words, pos


def _lines_19_22(pos, text):
    start = text.index('start of the word', pos)  # split
    stop = text.index('end of the word', start)
    pos += stop - start + len(text[start:stop].strip().lower())
    check_the_spelling_of_this_word(text[start:stop].strip().lower())  # split
    return pos
