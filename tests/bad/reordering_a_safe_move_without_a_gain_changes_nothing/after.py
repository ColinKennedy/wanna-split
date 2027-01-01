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


def summarize(path, target):
    total = _lines_30_36(path)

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
def _lines_30_36(path):
    text = read_text(path)
    rows = parse_rows(text)
    total = 0
    header = rows[0]
    column = header.index("amount")
    for row in rows[1:]:
        total += int(row[column])
    return total


def collect(path, store):
    failures = []
    orders = _lines_53_59(path)

    for order in orders:
        try:
            store.save(order)
        except ValueError as error:
            failures.append((order, str(error)))

    if failures:
        notify(path, failures)

    return len(orders) - len(failures)


# WS201
def _lines_53_59(path):
    text = read_text(path)
    rows = parse_rows(text)
    header = rows[0]
    columns = index_columns(header)
    orders = []
    for row in rows[1:]:
        orders.append(make_order(row, columns))
    return orders


def load(path, store):
    text = read_text(path)
    failures = []
    rows = parse_rows(text)
    for row in rows:
        store.save(row, failures)
    return failures
