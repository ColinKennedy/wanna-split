"""The suffix must check and consume the local result.

A required result of a scan can own its failure path.

``Was`` compares with ``load`` in
bad/postconditions_checked_derivations_finish_the_fallback_within_its_exception_boundary.
"""


# Was: logger.warning(reason)
# Now: logger.warning(zone)
def load(zone):
    label = _lines_13_32(zone)
    return publish(label)


# WS201
def _lines_13_32(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(zone)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label


# Was: logger.warning(reason)
# Now: queue.send(reason)
def load_2(zone):
    label = _lines_39_58(zone)
    return publish(label)


# WS201
def _lines_39_58(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                queue.send(reason)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label


# Was: raise Missing(reason)
# Now: raise Missing(zone)
def load_3(zone):
    label = _lines_65_84(zone)
    return publish(label)


# WS201
def _lines_65_84(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(zone)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label


# Was: if len(sources) != 1:
# Now: if len(zone) != 1:
def load_4(zone):
    label = _lines_91_110(zone)
    return publish(label)


# WS201
def _lines_91_110(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(zone) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label


# Was: sources = {row.source for row in records}
# Now: sources = {row.source for row in history}
def load_5(zone):
    label = _lines_117_136(zone)
    return publish(label)


# WS201
def _lines_117_136(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = {row.source for row in history}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label


# Was: label = render(first)
# Now: label = render(zone)
def load_6(zone):
    label = _lines_143_162(zone)
    return publish(label)


# WS201
def _lines_143_162(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(zone)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label


# Was: first = min(records)
# Now: first = records.pop()
def load_7(zone):
    label = _lines_169_188(zone)
    return publish(label)


# WS201
def _lines_169_188(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = records.pop()
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label


# Was: raise Unknown(zone)
# Now: raise Unknown(zone, records)
def load_8(zone):
    try:
        label = cached(zone)
    except Missing:
        label = _lines_198_214(zone)
    return publish(label)


# WS201
def _lines_198_214(zone):
    try:
        records = set()
        for sensor in discover(zone):
            reading = read(sensor)
            if reading.valid:
                records.add(reading)
        if not records:
            reason = f'no readings in {zone}'
            logger.warning(reason)
            raise Missing(reason)
        sources = {row.source for row in records}
        if len(sources) != 1:
            raise Ambiguous(sources)
        first = min(records)
        label = render(first)
    except (Missing, Ambiguous):
        raise Unknown(zone, records)
    return label


# Was: return publish(label)
# Now: return publish(label, sources)
def load_9(zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = _lines_225_229(zone)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = _lines_234_236(records)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return publish(label, sources)


# WS201
def _lines_225_229(zone):
    records = set()
    for sensor in discover(zone):
        reading = read(sensor)
        if reading.valid:
            records.add(reading)
    return records


# WS202
def _lines_234_236(records):
    sources = {row.source for row in records}
    if len(sources) != 1:
        raise Ambiguous(sources)
    return sources


# Was: def load(zone):
# Now: def load(zone, len):
def load_10(zone, len):
    label = _lines_247_266(len, zone)
    return publish(label)


# WS201
def _lines_247_266(len, zone):
    try:
        label = cached(zone)
    except Missing:
        try:
            records = set()
            for sensor in discover(zone):
                reading = read(sensor)
                if reading.valid:
                    records.add(reading)
            if not records:
                reason = f'no readings in {zone}'
                logger.warning(reason)
                raise Missing(reason)
            sources = {row.source for row in records}
            if len(sources) != 1:
                raise Ambiguous(sources)
            first = min(records)
            label = render(first)
        except (Missing, Ambiguous):
            raise Unknown(zone)
    return label
