"""An empty list moves up.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def import_orders(path, store):
    text = read_text(path)
    rows = parse_rows(text)
    failures = []
    header = rows[0]
    columns = {name: index for index, name in enumerate(header)}
    orders = []
    for row in rows[1:]:
        number = row[columns["number"]]
        amount = int(row[columns["amount"]])
        orders.append((number, amount))

    for order in orders:
        try:
            store.save(order)
        except ValueError as error:
            failures.append((order[0], str(error)))

    if failures:
        notify(path, failures)

    return len(orders) - len(failures)
