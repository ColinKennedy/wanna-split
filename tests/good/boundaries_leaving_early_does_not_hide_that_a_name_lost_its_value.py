"""Leaving early does not hide that a name lost its value.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def scan(text, pos, words, error):
    for word in split_into_words(text, pos):  # split
        try:
            words.append(check_the_spelling_of_this_word(word))
        except ValueError as error:
            report_that_there_is_a_mistake(error, word, text)
            continue  # split
    return words, error
