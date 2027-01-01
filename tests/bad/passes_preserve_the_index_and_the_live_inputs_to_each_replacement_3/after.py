"""Preserve the index and the live inputs to each replacement.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``build`` in
bad/passes_disclose_updates_through_both_fields_and_return_the_index_for_the_second_pass.
"""


def build(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (lookup := policy(row)) != 'save':
            if lookup == 'merge':
                row.clear()
                row.update(self.resolve(k, sources, kept))
            elif lookup == 'restore':
                saved = row.pop('extra')
                row.clear()
                row.update(self.resolve(k, sources, kept))
                row['extra'] = saved
        else:
            lookup[k] = self.resolve(k, sources, kept)

    _lines_26_32(gathered, lookup)
    if lookup:
        attach(lookup)
    return gathered


# WS208
def _lines_26_32(gathered, lookup):
    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
