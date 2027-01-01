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


# Was: if parts is None:
# Was: warn(data)
# Now: if parts is not None:
def configure_2(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is not None:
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


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: return FormatError(f"bad source {self.source}")
def configure_3(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        return FormatError(f"bad source {self.source}")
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


def configure_4(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        warn(data)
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


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: raise FormatError(f"bad source {data}")
def configure_5(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {data}")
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


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: raise FormatError(f"bad source {[data for data in data]}")
def configure_6(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {[data for data in data]}")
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


# Was: warn(data)
# Was: else:
# Now: elif self.enabled:
def configure_7(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    elif self.enabled:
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


# Was: parts = PATTERN.parse(self.source)
# Was: warn(data)
# Now: parts = PATTERN.parse(data)
def configure_8(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(data)
    if parts is None:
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


# Was: parts = PATTERN.parse(self.source)
# Was: warn(data)
# Now: parts = self.cache.pop(self.source)
def configure_9(self, data):
    data["level"] = self.level
    parts = self.cache.pop(self.source)
    if parts is None:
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


def configure_10(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.pop("title")}
        if region := parts.pop("location"):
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


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: raise FormatError(f"bad source {self.sources.pop()}")
def configure_11(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.sources.pop()}")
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


# Was: warn(data)
# Was: if region := parts.read("location"):
# Now: if region := another.read("location"):
def configure_12(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := another.read("location"):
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


# Was: warn(data)
# Was: if region := parts.read("location"):
# Now: if region := parts.read("title"):
def configure_13(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("title"):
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


# Was: warn(data)
# Was: entry["region"] = region
# Now: entry["title"] = region
def configure_14(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["title"] = region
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


# Was: warn(data)
# Was: entry["region"] = region
# Now: data["region"] = region
def configure_15(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            data["region"] = region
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


# Was: warn(data)
# Was: entry["region"] = region
# Now: entry["region"] = other
def configure_16(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = other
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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data["entries"].append(parts)
def configure_17(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(parts)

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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data["entries"].append(entry, region)
def configure_18(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry, region)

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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data["entries"].append(entry); notify()
def configure_19(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry); notify()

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


# Was: warn(data)
# Now: flush()
def configure_20(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)
        flush()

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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data[choose()].append(entry)
def configure_21(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data[choose()].append(entry)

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


# Was: warn(data)
# Was: return data
# Now: return data, parts
def configure_22(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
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
    return data, parts


# Was: warn(data)
# Was: return data
# Now: return data, region
def configure_23(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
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
    return data, region


# Was: warn(data)
# Was: return data
# Now: return data, entry
def configure_24(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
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
    return data, entry


# Was: warn(data)
# Now: def capture():
# Now: return parts
def configure_25(self, data):
    data["level"] = self.level
    parts = PATTERN.parse(self.source)
    if parts is None:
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
    def capture():
        return parts
    return data


# Was: warn(data)
# Now: global parts
def configure_26(self, data):
    data["level"] = self.level
    global parts
    parts = PATTERN.parse(self.source)
    if parts is None:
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
