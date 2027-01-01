"""An object is shared but a new value comes back.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def scan(text, pos, words, error):
    start = text.index('start of the word', pos)  # split
    stop = text.index('end of the word', start)
    word = text[start:stop].strip().lower()
    words.append(word)
    pos += len(word) + stop - start  # split
    return words, pos
