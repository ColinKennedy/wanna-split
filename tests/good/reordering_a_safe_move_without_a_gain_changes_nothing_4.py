"""A safe move without a gain changes nothing.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def load(path, store):
    text = read_text(path)
    failures = []
    rows = parse_rows(text)
    for row in rows:
        store.save(row, failures)
    return failures
