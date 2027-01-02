"""Update two fields in place then build the last value.

A returned mapping can have several independently populated sections.

Both loops reuse these spellings for independent temporaries.
"""


def export(self, folder):
    document = load_template()

    _lines_12_33(document, folder, self)

    _lines_35_52(document, self)

    summary = _lines_54_63()

    document['summary'] = summary
    return document


# WS209, changes document
def _lines_12_33(document, folder, self):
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


# WS209, changes document
def _lines_35_52(document, self):
    details = document['extra']['details']
    labels = self.get_labels()
    if labels:
        details['labels'].append(labels)
    else:
        del details['labels']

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


# WS201
def _lines_54_63():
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
