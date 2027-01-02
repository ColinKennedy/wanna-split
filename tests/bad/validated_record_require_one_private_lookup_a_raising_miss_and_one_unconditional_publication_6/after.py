"""Require one private lookup a raising miss and one unconditional publication.

Build and validate a record before looking up its destination.

``Was`` compares with ``configure`` in
bad/validated_record_require_one_private_lookup_a_raising_miss_and_one_unconditional_publication.
"""


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: raise FormatError(f"bad source {[data for data in data]}")
def configure(self, data):
    data["level"] = self.level
    _lines_15_22(data, self)

    options = _lines_24_33()
    data["options"] = options
    return data


# WS209
def _lines_15_22(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {[data for data in data]}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_24_33():
    options = Table.create()
    bounds = ""
    if MIN is not None:
        bounds = ">=" + MIN
    if MAX is not None:
        if bounds:
            bounds += ","
        bounds += "<" + MAX
    options["requires"] = ["runtime" + bounds]
    options["backend"] = "local"
    return options
