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


# Was: if panel.omit(code):
# Now: if panel.busy():
def refresh_2(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.busy():
            continue
        value = records[code]
        panel.legend.insert(label(code, value))

    panel.show_totals(query)


# Was: value = records[code]
# Now: value = query.default
def refresh_3(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        value = query.default
        panel.legend.insert(label(code, value))

    panel.show_totals(query)


# Was: panel.legend.insert(label(code, value))
# Now: panel.legend.insert(label(query))
def refresh_4(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        value = records[code]
        panel.legend.insert(label(query))

    panel.show_totals(query)


# Now: audit(code)
def refresh_5(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        audit(code)
        value = records[code]
        panel.legend.insert(label(code, value))

    panel.show_totals(query)


# Now: panel.reset()
def refresh_6(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        panel.reset()
        value = records[code]
        panel.legend.insert(label(code, value))

    panel.show_totals(query)


# Now: query.clear()
def refresh_7(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        query.clear()
        value = records[code]
        panel.legend.insert(label(code, value))

    panel.show_totals(query)


# Was: value = records[code]
# Now: query = records[code]
# Now: value = query
def refresh_8(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        query = records[code]
        value = query
        panel.legend.insert(label(code, value))

    panel.show_totals(query)
