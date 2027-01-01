"""Preserve the existing interface and scope checks.

A returned mapping can have several independently populated sections.

``Was`` compares with ``export`` in
bad/mapping_sections_update_two_fields_in_place_then_build_the_last_value.
"""


# Was: if labels:
# Now: if (details := labels):
def export(self, folder):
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

    details = document['extra']['details']
    labels = self.get_labels()
    if (details := labels):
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

    document['summary'] = summary
    return document


# Was: if labels:
# Now: if (self := labels):
def export_2(self, folder):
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

    details = document['extra']['details']
    labels = self.get_labels()
    if (self := labels):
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

    document['summary'] = summary
    return document


# Was: if labels:
# Now: if (document := labels):
def export_3(self, folder):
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

    details = document['extra']['details']
    labels = self.get_labels()
    if (document := labels):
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

    document['summary'] = summary
    return document


# Was: for key, spec in self.optional.items():
# Now: for details, spec in self.optional.items():
def export_4(self, folder):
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

    details = document['extra']['details']
    labels = self.get_labels()
    if labels:
        details['labels'].append(labels)
    else:
        del details['labels']

    if self.optional:
        for details, spec in self.optional.items():
            value = encode(key, spec)
            document['groups']['extra'].append(value.text())
    else:
        del document['groups']

    if not details:
        del document['extra']['details']
    if not document['extra']:
        del document['extra']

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

    document['summary'] = summary
    return document


# Now: inspect(labels)
def export_5(self, folder):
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

    inspect(labels)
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

    document['summary'] = summary
    return document


# Now: def use_labels():
# Now: return labels
def export_6(self, folder):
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

    def use_labels():
        return labels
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

    document['summary'] = summary
    return document
