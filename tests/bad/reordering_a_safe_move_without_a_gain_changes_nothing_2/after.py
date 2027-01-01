"""A safe move without a gain changes nothing.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def summarize(path, target):
    total = _lines_8_14(path)

    if total > 1000:
        target.warn(path)
        target.write("too much", total)
    elif total < 0:
        target.warn(path)
        target.write("too little", total)
    else:
        target.write("total", total)

    target.close()
    return total


# WS201
def _lines_8_14(path):
    text = read_text(path)
    rows = parse_rows(text)
    total = 0
    header = rows[0]
    column = header.index("amount")
    for row in rows[1:]:
        total += int(row[column])
    return total
