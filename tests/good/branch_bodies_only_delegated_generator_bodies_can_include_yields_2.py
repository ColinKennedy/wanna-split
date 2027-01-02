"""Only delegated generator bodies can include yields.

The caller retains every decision. A plan covers all corresponding bodies.
"""


def stream(path):
    text = path.read_text()
    records = text.splitlines()
    entries = parse(records)
    if entries:
        yield entries
