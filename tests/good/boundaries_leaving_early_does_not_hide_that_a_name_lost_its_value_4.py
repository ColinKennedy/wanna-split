"""Leaving early does not hide that a name lost its value.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def scan(text, pos, words, error):
    try:
        first_word = find_the_first_word(text, pos)
        del pos  # split
        check_the_spelling_of_this_word(first_word, text)  # split
    except ValueError:
        report_the_position(pos)
    return words
