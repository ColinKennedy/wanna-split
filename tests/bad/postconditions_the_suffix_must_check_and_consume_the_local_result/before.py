"""The suffix must check and consume the local result.

A required result of a scan can own its failure path.

``Was`` compares with ``load`` in
bad/postconditions_checked_derivations_finish_the_fallback_within_its_exception_boundary.
"""


# Was: logger.warning(reason)
# Now: logger.warning(zone)
def load(zone):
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
    return publish(label)


# Was: logger.warning(reason)
# Now: queue.send(reason)
def load_2(zone):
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
    return publish(label)


# Was: raise Missing(reason)
# Now: raise Missing(zone)
def load_3(zone):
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
    return publish(label)


# Was: if len(sources) != 1:
# Now: if len(zone) != 1:
def load_4(zone):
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
    return publish(label)


# Was: sources = {row.source for row in records}
# Now: sources = {row.source for row in history}
def load_5(zone):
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
    return publish(label)


# Was: label = render(first)
# Now: label = render(zone)
def load_6(zone):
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
    return publish(label)


# Was: first = min(records)
# Now: first = records.pop()
def load_7(zone):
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
    return publish(label)


# Was: raise Unknown(zone)
# Now: raise Unknown(zone, records)
def load_8(zone):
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
            raise Unknown(zone, records)
    return publish(label)


# Was: return publish(label)
# Now: return publish(label, sources)
def load_9(zone):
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
    return publish(label, sources)


# Was: def load(zone):
# Now: def load(zone, len):
def load_10(zone, len):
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
    return publish(label)
