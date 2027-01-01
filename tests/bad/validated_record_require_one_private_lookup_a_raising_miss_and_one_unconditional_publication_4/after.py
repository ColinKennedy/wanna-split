"""Require one private lookup a raising miss and one unconditional publication.

Build and validate a record before looking up its destination.
"""


def configure(self, data):
    data["level"] = self.level
    _lines_9_17(data, self)

    options = _lines_19_28()
    data["options"] = options
    return data


# WS209
def _lines_9_17(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        warn(data)
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_19_28():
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
