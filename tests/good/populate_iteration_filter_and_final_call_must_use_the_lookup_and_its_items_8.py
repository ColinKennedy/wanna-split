"""Iteration filter and final call must use the lookup and its items.

Keep a filtered set of updates together, without absorbing other effects.

``Was`` compares with ``refresh`` in
bad/populate_one_operation_looks_up_filters_and_delivers_items_to_the_panel.
"""


# Was: value = records[code]
# Now: query = records[code]
# Now: value = query
def refresh(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        query = records[code]
        value = query
        panel.legend.insert(label(code, value))

    panel.show_totals(query)
