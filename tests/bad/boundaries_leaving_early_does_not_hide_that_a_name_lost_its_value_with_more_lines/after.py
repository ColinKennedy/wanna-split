"""Leaving early does not hide that a name lost its value.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def scan(text, pos, words, error):
    return _lines_8_14(error, pos, text, words)


def _lines_8_14(error, pos, text, words):
    for word in split_into_words(text, pos):  # split
        try:
            words.append(check_the_spelling_of_this_word(word))
        except ValueError as error:
            report_that_there_is_a_mistake(error, word, text)
            continue  # split
    return words, error


def scan_2(text, pos, words, error):
    return _lines_18_24(error, pos, text, words)


def _lines_18_24(error, pos, text, words):
    for word in split_into_words(text, pos):
        try:  # split
            words.append(check_the_spelling_of_this_word(word))
        except ValueError as error:
            report_that_there_is_a_mistake(error, word, text)
            continue  # split
    return words, error


def scan_3(text, pos, words, error):
    try:
        first_word = find_the_first_word(text, pos)  # split
        del pos
        check_the_spelling_of_this_word(first_word, text)  # split
    except ValueError:
        report_the_position(pos)
    return words


def scan_4(text, pos, words, error):
    try:
        first_word = find_the_first_word(text, pos)
        del pos  # split
        check_the_spelling_of_this_word(first_word, text)  # split
    except ValueError:
        report_the_position(pos)
    return words
