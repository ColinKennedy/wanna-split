"""One operation looks up filters and delivers items to the panel.

Keep a filtered set of updates together, without absorbing other effects.
"""


def refresh(panel, query):
    panel.clear()

    records = panel.store.lookup(query)
    for code in sorted(records.keys()):
        if panel.omit(code):
            continue
        value = records[code]
        panel.legend.insert(label(code, value))

    panel.show_totals(query)
