"""A safe move without a gain changes nothing.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def convert(path, target):
    text = read_text(path)
    rows = parse_rows(text)
    failures = []
    header = rows[0]
    columns = index_columns(header)
    width = len(columns)

    for row in rows[1:]:
        if len(row) != width:
            failures.append(row)
            continue
        target.write(row, columns)

    if failures:
        target.write_failures(header, failures)
        target.attach(path, text)

    target.close()
    return width - len(failures)
