"""Require consecutive sections on distinct keys and matching guarded deletions.

A returned mapping can have several independently populated sections.

``Was`` compares with ``export`` in
bad/mapping_sections_update_two_fields_in_place_then_build_the_last_value.
"""


# Was: details = document['extra']['details']
# Now: details = directory['extra']['details']
def export(self, folder):
    document = _lines_13_36(folder, self)

    details = _lines_38_43(self)

    if self.optional:
        for key, spec in self.optional.items():
            value = encode(key, spec)
            document['groups']['extra'].append(value.text())
    else:
        del document['groups']

    if not details:
        del document['extra']['details']
    if not document['extra']:
        del document['extra']

    summary = _lines_57_66()

    document['summary'] = summary
    return document


# WS201
def _lines_13_36(folder, self):
    document = load_template()

    header = document['header']
    header['name'] = self.name
    match = parse(self.contact)
    if match is None:
        raise ValueError(self.contact)
    else:
        entry = {'name': match.name}
        if email := match.email:
            entry['email'] = email
        header['contacts'].append(entry)

    if folder:
        target = folder / self.filename
        resolved = target.resolve()
        if resolved.exists():
            header['link'] = self.filename
        else:
            del header['link']

    for key, spec in self.required.items():
        value = encode(key, spec)
        header['fields'].append(value.text())
    return document


# WS201
def _lines_38_43(self):
    details = directory['extra']['details']
    labels = self.get_labels()
    if labels:
        details['labels'].append(labels)
    else:
        del details['labels']
    return details


# WS201
def _lines_57_66():
    summary = Table()
    version = ''
    if MIN_VERSION:
        version += MIN_VERSION
    if MAX_VERSION:
        if version:
            version += ','
        version += MAX_VERSION
    summary['version'] = version
    summary['format'] = 'csv'
    return summary
