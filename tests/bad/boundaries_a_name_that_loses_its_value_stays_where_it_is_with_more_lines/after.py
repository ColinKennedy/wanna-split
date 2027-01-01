"""A name that loses its value stays where it is.

Check the candidate boundaries before the planner ranks or rejects them.

The handler deletes 'error'. A helper would hide that from the caller.
"""


def scan(text, pos, words, error):
    return _lines_10_15(error, pos, text, words)


def _lines_10_15(error, pos, text, words):
    try:  # split
        words.extend(split_into_words(text, pos))
        words.remove(find_the_longest_word(words))
    except ValueError as error:
        report_that_there_are_no_words(error, text, pos)  # split
    return words, error
