"""Require one private lookup a raising miss and one unconditional publication.

Build and validate a record before looking up its destination.
"""


def configure(self, data):
    data["level"] = self.level
    _lines_9_16(data, self)

    options = _lines_18_27()
    data["options"] = options
    return data


# WS209
def _lines_9_16(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.pop("title")}
        if region := parts.pop("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_18_27():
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
