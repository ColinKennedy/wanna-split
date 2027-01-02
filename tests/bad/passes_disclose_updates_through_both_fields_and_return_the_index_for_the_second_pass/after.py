"""Disclose updates through both fields and return the index for the second pass.

Each pass keeps its position, iteration order and updates to shared data.
"""


def build(self, gathered, sources):
    lookup = _lines_8_21(gathered, self, sources)

    _lines_23_29(gathered, lookup)
    if lookup:
        attach(lookup)
    return gathered


# WS209, changes gathered
def _lines_8_21(gathered, self, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (action := policy(row)) != 'save':
            if action == 'merge':
                row.clear()
                row.update(self.resolve(k, sources, kept))
            elif action == 'restore':
                saved = row.pop('extra')
                row.clear()
                row.update(self.resolve(k, sources, kept))
                row['extra'] = saved
        else:
            lookup[k] = self.resolve(k, sources, kept)
    return lookup


# WS209, changes gathered
def _lines_23_29(gathered, lookup):
    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
