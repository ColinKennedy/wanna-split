"""Require consecutive sections on distinct keys and matching guarded deletions.

A returned mapping can have several independently populated sections.

``Was`` compares with ``export`` in
bad/mapping_sections_update_two_fields_in_place_then_build_the_last_value.
"""


# Was: header = document['header']
# Now: header = document['extra']
def export(self, folder):
    document = _lines_13_36(folder, self)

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

    summary = _lines_57_66()

    document['summary'] = summary
    return document


# WS201
def _lines_13_36(folder, self):
    document = load_template()

    header = document['extra']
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


# Was: header = document['header']
# Now: header = document[select()]
def export_2(self, folder):
    document = _lines_75_98(folder, self)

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

    summary = _lines_119_128()

    document['summary'] = summary
    return document


# WS201
def _lines_75_98(folder, self):
    document = load_template()

    header = document[select()]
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
def _lines_119_128():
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


# Was: details = document['extra']['details']
# Now: details = directory['extra']['details']
def export_3(self, folder):
    document = _lines_137_160(folder, self)

    details = _lines_162_167(self)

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

    summary = _lines_181_190()

    document['summary'] = summary
    return document


# WS201
def _lines_137_160(folder, self):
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
def _lines_162_167(self):
    details = directory['extra']['details']
    labels = self.get_labels()
    if labels:
        details['labels'].append(labels)
    else:
        del details['labels']
    return details


# WS201
def _lines_181_190():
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


# Was: del header['link']
# Now: del header['other']
def export_4(self, folder):
    document = _lines_199_222(folder, self)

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

    summary = _lines_243_252()

    document['summary'] = summary
    return document


# WS201
def _lines_199_222(folder, self):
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
            del header['other']

    for key, spec in self.required.items():
        value = encode(key, spec)
        header['fields'].append(value.text())
    return document


# WS201
def _lines_243_252():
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


# Was: del document['groups']
# Now: del document['header']
def export_5(self, folder):
    document = _lines_261_284(folder, self)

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
        del document['header']

    if not details:
        del document['extra']['details']
    if not document['extra']:
        del document['extra']

    summary = _lines_305_314()

    document['summary'] = summary
    return document


# WS201
def _lines_261_284(folder, self):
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
def _lines_305_314():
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


# Was: document['groups']['extra'].append(value.text())
# Was: del document['groups']
# Now: document['header']['extra'].append(value.text())
# Now: del document['header']
def export_6(self, folder):
    document = _lines_325_348(folder, self)

    details = document['extra']['details']
    labels = self.get_labels()
    if labels:
        details['labels'].append(labels)
    else:
        del details['labels']

    if self.optional:
        for key, spec in self.optional.items():
            value = encode(key, spec)
            document['header']['extra'].append(value.text())
    else:
        del document['header']

    if not details:
        del document['extra']['details']
    if not document['extra']:
        del document['extra']

    summary = _lines_369_378()

    document['summary'] = summary
    return document


# WS201
def _lines_325_348(folder, self):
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
def _lines_369_378():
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


# Was: if not document['extra']:
# Now: if not document['groups']:
def export_7(self, folder):
    document = _lines_387_410(folder, self)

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
    if not document['groups']:
        del document['extra']

    summary = _lines_431_440()

    document['summary'] = summary
    return document


# WS201
def _lines_387_410(folder, self):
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
def _lines_431_440():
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


# Was: del document['extra']['details']
# Now: del document['extra']['other']
def export_8(self, folder):
    document = _lines_449_472(folder, self)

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
        del document['extra']['other']
    if not document['extra']:
        del document['extra']

    summary = _lines_493_502()

    document['summary'] = summary
    return document


# WS201
def _lines_449_472(folder, self):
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
def _lines_493_502():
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


# Now: audit()
def export_9(self, folder):
    document = _lines_510_533(folder, self)

    audit()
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

    summary = _lines_555_564()

    document['summary'] = summary
    return document


# WS201
def _lines_510_533(folder, self):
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
def _lines_555_564():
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


# Now: unused = fetch()
def export_10(self, folder):
    document = _lines_572_595(folder, self)

    details = document['extra']['details']
    unused = fetch()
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

    summary = _lines_617_626()

    document['summary'] = summary
    return document


# WS201
def _lines_572_595(folder, self):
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
def _lines_617_626():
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


# Was: header['name'] = self.name
# Now: external['name'] = self.name
def export_11(self, folder):
    document = _lines_635_658(folder, self)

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

    summary = _lines_679_688()

    document['summary'] = summary
    return document


# WS201
def _lines_635_658(folder, self):
    document = load_template()

    header = document['header']
    external['name'] = self.name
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
def _lines_679_688():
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


# Was: entry = {'name': match.name}
# Now: entry = self.contact
def export_12(self, folder):
    document = _lines_697_720(folder, self)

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

    summary = _lines_741_750()

    document['summary'] = summary
    return document


# WS201
def _lines_697_720(folder, self):
    document = load_template()

    header = document['header']
    header['name'] = self.name
    match = parse(self.contact)
    if match is None:
        raise ValueError(self.contact)
    else:
        entry = self.contact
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
def _lines_741_750():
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


# Now: audit(details)
def export_13(self, folder):
    document = _lines_758_781(folder, self)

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

    summary = _lines_802_811()

    audit(details)
    document['summary'] = summary
    return document


# WS201
def _lines_758_781(folder, self):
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
def _lines_802_811():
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
