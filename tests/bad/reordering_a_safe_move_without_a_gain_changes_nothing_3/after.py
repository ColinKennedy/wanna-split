"""A safe move without a gain changes nothing.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def collect(path, store):
    failures = []
    orders = _lines_9_15(path)

    for order in orders:
        try:
            store.save(order)
        except ValueError as error:
            failures.append((order, str(error)))

    if failures:
        notify(path, failures)

    return len(orders) - len(failures)


# WS201
def _lines_9_15(path):
    text = read_text(path)
    rows = parse_rows(text)
    header = rows[0]
    columns = index_columns(header)
    orders = []
    for row in rows[1:]:
        orders.append(make_order(row, columns))
    return orders
