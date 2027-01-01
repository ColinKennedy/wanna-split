"""Require one private lookup a raising miss and one unconditional publication.

Build and validate a record before looking up its destination.
"""


# Was: if parts is None:
# Was: warn(data)
# Now: if self.source is None:
def configure(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if self.source is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)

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
    data["options"] = options
    return data
