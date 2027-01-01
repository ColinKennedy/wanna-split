"""The filter update restore and deferred application must remain connected.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``build`` in
bad/passes_disclose_updates_through_both_fields_and_return_the_index_for_the_second_pass.
"""


def build(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['other'].items() if row is None or policy(row) == 'save'}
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
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: if row is not None and (action := policy(row)) != 'save':
# Now: if row is not None and (row := policy(row)) != 'save':
def build_2(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (row := policy(row)) != 'save':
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
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: if row is not None and (action := policy(row)) != 'save':
# Now: if row is not None and (sources := policy(row)) != 'save':
def build_3(self, gathered, sources):
    lookup = {}
    kept = {k for k, row in gathered['candidates'].items() if row is None or policy(row) == 'save'}
    for k, row in gathered['candidates'].items():
        if row is not None and (sources := policy(row)) != 'save':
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
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: row['extra'] = saved
# Now: row['other'] = saved
def build_4(self, gathered, sources):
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
                row['other'] = saved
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


# Was: lookup[k] = self.resolve(k, sources, kept)
# Now: lookup[k] = self.other(k, sources, kept)
def build_5(self, gathered, sources):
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
            lookup[k] = self.other(k, sources, kept)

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


# Was: for item in gathered['waiting']:
# Now: for item in other['waiting']:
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

    for item in other['waiting']:
        flag = item['attributes'].pop('pending', None)
        if flag is None:
            continue
        result = resolve(item.copy(), flag, lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: result = resolve(item.copy(), flag, lookup)
# Now: result = resolve(item.copy(), flag, sources)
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
        result = resolve(item.copy(), flag, sources)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: result = resolve(item.copy(), flag, lookup)
# Now: result = resolve(item.copy(), (other := flag), lookup)
def build_8(self, gathered, sources):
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
        result = resolve(item.copy(), (other := flag), lookup)
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: item.update(result)
# Now: other.update(result)
def build_9(self, gathered, sources):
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
        item.clear()
        other.update(result)
    if lookup:
        attach(lookup)
    return gathered


# Was: attach(lookup)
# Now: attach(action)
def build_10(self, gathered, sources):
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
        item.clear()
        item.update(result)
    if lookup:
        attach(action)
    return gathered


# Now: del flag
def build_11(self, gathered, sources):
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
        del flag
        item.clear()
        item.update(result)
    if lookup:
        attach(lookup)
    return gathered
