"""Preserve the index and the live inputs to each replacement.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``build`` in
bad/passes_disclose_updates_through_both_fields_and_return_the_index_for_the_second_pass.
"""


# Was: saved = row.pop('extra')
# Was: row['extra'] = saved
# Now: kept = row.pop('extra')
# Now: row['extra'] = kept
def build(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (action := policy(row)) != 'save':
            if action == 'merge':
                row.clear()
                row.update(self.resolve(k, sources, kept))
            elif action == 'restore':
                kept = row.pop('extra')
                row.clear()
                row.update(self.resolve(k, sources, kept))
                row['extra'] = kept
        else:
            lookup[k] = self.resolve(k, sources, kept)

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: saved = row.pop('extra')
# Was: row['extra'] = saved
# Now: lookup = row.pop('extra')
# Now: row['extra'] = lookup
def build_2(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (action := policy(row)) != 'save':
            if action == 'merge':
                row.clear()
                row.update(self.resolve(k, sources, kept))
            elif action == 'restore':
                lookup = row.pop('extra')
                row.clear()
                row.update(self.resolve(k, sources, kept))
                row['extra'] = lookup
        else:
            lookup[k] = self.resolve(k, sources, kept)

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


def build_3(self, gathered, sources):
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

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


def build_4(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (kept := policy(row)) != 'save':
            if kept == 'merge':
                row.clear()
                row.update(self.resolve(k, sources, kept))
            elif kept == 'restore':
                saved = row.pop('extra')
                row.clear()
                row.update(self.resolve(k, sources, kept))
                row['extra'] = saved
        else:
            lookup[k] = self.resolve(k, sources, kept)

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


def build_5(self, gathered, sources):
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

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Now: result = item.pop('extra')
# Now: item['extra'] = result
def build_6(self, gathered, sources):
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

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        result = item.pop('extra')
        item.clear()
        item.update(result)
        item['extra'] = result
    if lookup:
        attach(lookup)
    return gathered


# Now: extra = item.pop('extra')
# Now: item['extra'] = extra
def build_7(self, gathered, sources):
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

    for item in gathered['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        extra = item.pop('extra')
        item.clear()
        item.update(result)
        item['extra'] = extra
    if lookup:
        attach(lookup)
    return gathered
