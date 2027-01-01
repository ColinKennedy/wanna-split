"""Iteration filter and final call must use the lookup and its items.

Keep a filtered set of updates together, without absorbing other effects.

``Was`` compares with ``refresh`` in
bad/populate_one_operation_looks_up_filters_and_delivers_items_to_the_panel.
"""


# Was: for code in sorted(records.keys()):
# Now: for code in query:
def refresh(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in query:
        if panel.omit(code):
            continue
        value = records[code]
        panel.legend.insert(label(code, value))

    panel.show_totals(query)
