"""A name that loses its value stays where it is.

Check the candidate boundaries before the planner ranks or rejects them.

The handler deletes 'error'. A helper would hide that from the caller.
"""


def scan(text, pos, words, error):
    try:  # split
        words.extend(split_into_words(text, pos))
        words.remove(find_the_longest_word(words))
    except ValueError as problem:
        report_that_there_are_no_words(problem, text, pos)  # split
    return words, error
