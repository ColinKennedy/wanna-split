"""Preserve the index and the live inputs to each replacement.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``build`` in
bad/passes_disclose_updates_through_both_fields_and_return_the_index_for_the_second_pass.
"""


def build(self, gathered, sources):
    lookup = _lines_11_24(gathered, self, sources)

    _lines_26_32(gathered, lookup)
    if lookup:
        attach(lookup)
    return gathered


# WS201
def _lines_11_24(gathered, self, sources):
    lookup = {}
    kept = {k for k, kept in gathered['candidates'].items() if kept is None or policy(kept) == 'save'}
    for k, kept in gathered['candidates'].items():
        if kept is not None and (action := policy(kept)) != 'save':
            if action == 'merge':
                kept.clear()
                kept.update(self.resolve(k, sources, kept))
            elif action == 'restore':
                saved = kept.pop('extra')
                kept.clear()
                kept.update(self.resolve(k, sources, kept))
                kept['extra'] = saved
        else:
            lookup[k] = self.resolve(k, sources, kept)
    return lookup


# WS208
def _lines_26_32(gathered, lookup):
    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
