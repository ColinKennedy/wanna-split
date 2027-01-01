"""Require one private lookup a raising miss and one unconditional publication.

Build and validate a record before looking up its destination.
"""


# Was: if parts is None:
# Was: warn(data)
# Now: if self.source is None:
def configure(self, data):
    data["level"] = self.level
    _lines_12_19(data, self)

    options = _lines_21_30()
    data["options"] = options
    return data


# WS209
def _lines_12_19(data, self):
    parts = PATTERN.parse(self.source)
    if self.source is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_21_30():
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


# Was: if parts is None:
# Was: warn(data)
# Now: if parts is not None:
def configure_2(self, data):
    data["level"] = self.level
    _lines_40_47(data, self)

    options = _lines_49_58()
    data["options"] = options
    return data


# WS209
def _lines_40_47(data, self):
    parts = PATTERN.parse(self.source)
    if parts is not None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_49_58():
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

    options = _lines_77_86()
    data["options"] = options
    return data


# WS201
def _lines_77_86():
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


def configure_4(self, data):
    data["level"] = self.level
    _lines_93_101(data, self)

    options = _lines_103_112()
    data["options"] = options
    return data


# WS209
def _lines_93_101(data, self):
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
def _lines_103_112():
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


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: raise FormatError(f"bad source {data}")
def configure_5(self, data):
    data["level"] = self.level
    _lines_122_129(data, self)

    options = _lines_131_140()
    data["options"] = options
    return data


# WS209
def _lines_122_129(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {data}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_131_140():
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


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: raise FormatError(f"bad source {[data for data in data]}")
def configure_6(self, data):
    data["level"] = self.level
    _lines_150_157(data, self)

    options = _lines_159_168()
    data["options"] = options
    return data


# WS209
def _lines_150_157(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {[data for data in data]}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_159_168():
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


# Was: warn(data)
# Was: else:
# Now: elif self.enabled:
def configure_7(self, data):
    data["level"] = self.level
    _lines_178_185(data, self)

    options = _lines_187_196()
    data["options"] = options
    return data


# WS209
def _lines_178_185(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    elif self.enabled:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_187_196():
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


# Was: parts = PATTERN.parse(self.source)
# Was: warn(data)
# Now: parts = PATTERN.parse(data)
def configure_8(self, data):
    data["level"] = self.level
    _lines_206_213(data, self)

    options = _lines_215_224()
    data["options"] = options
    return data


# WS209
def _lines_206_213(data, self):
    parts = PATTERN.parse(data)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_215_224():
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


# Was: parts = PATTERN.parse(self.source)
# Was: warn(data)
# Now: parts = self.cache.pop(self.source)
def configure_9(self, data):
    data["level"] = self.level
    _lines_234_241(data, self)

    options = _lines_243_252()
    data["options"] = options
    return data


# WS209
def _lines_234_241(data, self):
    parts = self.cache.pop(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_243_252():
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


def configure_10(self, data):
    data["level"] = self.level
    _lines_259_266(data, self)

    options = _lines_268_277()
    data["options"] = options
    return data


# WS209
def _lines_259_266(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.pop("title")}
        if region := parts.pop("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_268_277():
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


# Was: warn(data)
# Was: raise FormatError(f"bad source {self.source}")
# Now: raise FormatError(f"bad source {self.sources.pop()}")
def configure_11(self, data):
    data["level"] = self.level
    _lines_287_294(data, self)

    options = _lines_296_305()
    data["options"] = options
    return data


# WS209
def _lines_287_294(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.sources.pop()}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_296_305():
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


# Was: warn(data)
# Was: if region := parts.read("location"):
# Now: if region := another.read("location"):
def configure_12(self, data):
    data["level"] = self.level
    _lines_315_322(data, self)

    options = _lines_324_333()
    data["options"] = options
    return data


# WS209
def _lines_315_322(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := another.read("location"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_324_333():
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


# Was: warn(data)
# Was: if region := parts.read("location"):
# Now: if region := parts.read("title"):
def configure_13(self, data):
    data["level"] = self.level
    _lines_343_350(data, self)

    options = _lines_352_361()
    data["options"] = options
    return data


# WS209
def _lines_343_350(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("title"):
            entry["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_352_361():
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


# Was: warn(data)
# Was: entry["region"] = region
# Now: entry["title"] = region
def configure_14(self, data):
    data["level"] = self.level
    _lines_371_378(data, self)

    options = _lines_380_389()
    data["options"] = options
    return data


# WS209
def _lines_371_378(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["title"] = region
        data["entries"].append(entry)


# WS201
def _lines_380_389():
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


# Was: warn(data)
# Was: entry["region"] = region
# Now: data["region"] = region
def configure_15(self, data):
    data["level"] = self.level
    _lines_399_406(data, self)

    options = _lines_408_417()
    data["options"] = options
    return data


# WS209
def _lines_399_406(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            data["region"] = region
        data["entries"].append(entry)


# WS201
def _lines_408_417():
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


# Was: warn(data)
# Was: entry["region"] = region
# Now: entry["region"] = other
def configure_16(self, data):
    data["level"] = self.level
    _lines_427_434(data, self)

    options = _lines_436_445()
    data["options"] = options
    return data


# WS209
def _lines_427_434(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = other
        data["entries"].append(entry)


# WS201
def _lines_436_445():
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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data["entries"].append(parts)
def configure_17(self, data):
    data["level"] = self.level
    _lines_455_462(data, self)

    options = _lines_464_473()
    data["options"] = options
    return data


# WS209
def _lines_455_462(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(parts)


# WS201
def _lines_464_473():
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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data["entries"].append(entry, region)
def configure_18(self, data):
    data["level"] = self.level
    _lines_483_490(data, self)

    options = _lines_492_501()
    data["options"] = options
    return data


# WS209
def _lines_483_490(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry, region)


# WS201
def _lines_492_501():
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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data["entries"].append(entry); notify()
def configure_19(self, data):
    data["level"] = self.level
    _lines_511_518(data, self)

    options = _lines_520_529()
    data["options"] = options
    return data


# WS209
def _lines_511_518(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry); notify()


# WS201
def _lines_520_529():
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


# Was: warn(data)
# Now: flush()
def configure_20(self, data):
    data["level"] = self.level
    _lines_538_546(data, self)

    options = _lines_548_557()
    data["options"] = options
    return data


# WS209
def _lines_538_546(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data["entries"].append(entry)
        flush()


# WS201
def _lines_548_557():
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


# Was: warn(data)
# Was: data["entries"].append(entry)
# Now: data[choose()].append(entry)
def configure_21(self, data):
    data["level"] = self.level
    _lines_567_574(data, self)

    options = _lines_576_585()
    data["options"] = options
    return data


# WS209
def _lines_567_574(data, self):
    parts = PATTERN.parse(self.source)
    if parts is None:
        raise FormatError(f"bad source {self.source}")
    else:
        entry = {"title": parts.read("title")}
        if region := parts.read("location"):
            entry["region"] = region
        data[choose()].append(entry)


# WS201
def _lines_576_585():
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

    options = _lines_604_613()
    data["options"] = options
    return data, parts


# WS201
def _lines_604_613():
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

    options = _lines_632_641()
    data["options"] = options
    return data, region


# WS201
def _lines_632_641():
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

    options = _lines_660_669()
    data["options"] = options
    return data, entry


# WS201
def _lines_660_669():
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

    options = _lines_688_697()
    data["options"] = options
    def capture():
        return parts
    return data


# WS201
def _lines_688_697():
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

    options = _lines_718_727()
    data["options"] = options
    return data


# WS201
def _lines_718_727():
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
