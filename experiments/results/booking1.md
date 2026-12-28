# Booking · booking1

[Source](../cases/booking/source.py)

## Unaided

Editor `claude-haiku-5-5`

```python
def _validate(request):
    if not request["member"]:
        raise ValueError("member required")
    if request["minutes"] <= 0:
        raise ValueError("duration must be positive")
    if request["guests"] < 1:
        raise ValueError("empty group")


def _parse_start(raw):
    hours, minutes = raw.split(":")
    return int(hours) * 60 + int(minutes)


def _overlaps(left, right, offset, end):
    return left < end and offset < right


def _is_free(slots, offset, end):
    return not any(_overlaps(left, right, offset, end) for left, right in slots)


def _candidate_rooms(schedule, guests, offset, end):
    return [
        (room["capacity"], room["name"])
        for room in schedule
        if room["capacity"] >= guests and _is_free(room["occupied"], offset, end)
    ]


def reserve(request, schedule, save):
    _validate(request)

    offset = _parse_start(request["start"])
    end = offset + request["minutes"]

    choices = _candidate_rooms(schedule, request["guests"], offset, end)
    if not choices:
        return None

    _, selected = min(choices)
    save(request["member"], selected, offset, end)
    return selected
```

## Caller · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
reserve
Plan 1
Lines 2-7: (request) -> validate in order, preserving exceptions
Lines 9-13: (request) -> end, offset
  Keep internal: duration, hours, minutes, raw
```

```python
def _validate_request(request):
    if not request["member"]:
        raise ValueError("member required")
    if request["minutes"] <= 0:
        raise ValueError("duration must be positive")
    if request["guests"] < 1:
        raise ValueError("empty group")


def _time_window(request):
    raw = request["start"]
    hours, minutes = raw.split(":")
    offset = int(hours) * 60 + int(minutes)
    duration = request["minutes"]
    end = offset + duration
    return offset, end


def reserve(request, schedule, save):
    _validate_request(request)
    offset, end = _time_window(request)

    choices = []
    for room in schedule:
        if room["capacity"] < request["guests"]:
            continue
        for left, right in room["occupied"]:
            if left < end and offset < right:
                break
        else:
            choices.append((room["capacity"], room["name"]))

    if not choices:
        return None

    _, selected = min(choices)
    save(request["member"], selected, offset, end)
    return selected
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

In both, the entry point shows validation, time calculation, room filtering, `min` selection and then `save`, and both keep the smallest-capacity-then-name preference visible in `reserve`. A is easier to follow at the filtering step: `_candidate_rooms` states the rule as `room["capacity"] >= guests and _is_free(...)`, and the boundary rule that back-to-back bookings are allowed sits in the named `_overlaps` (strict `<`). B keeps that rule inline in `reserve`, where the reader has to decode a `continue`, a nested `break` and a `for`/`else` to see when a room is accepted. B's linear layout avoids some navigation, and its `_time_window` neatly returns both bounds. A's `_overlaps` adds a small extra hop with four positional arguments, and its `_parse_start` is a narrow helper that leaves the end calculation visible in `reserve`. On balance, A's named availability check is worth the extra calls.

Risk reported by the judge — Neither rewrite appears to change behavior. Both keep the original's lack of range checking on `start`, so values such as "25:99" are accepted.

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both keep validation in a helper and preserve the same order: validate, compute the time window, filter rooms, pick the minimum (capacity, name), then save. In B, `reserve` reads as a short sequence, and the rules have named homes: the half-open overlap test is in `_overlaps` (touching bookings do not conflict), and capacity and availability filtering are in `_candidate_rooms`. This replaces A's for/else-with-break, which a reader has to decode inline. B's `_parse_start` has a clear interface, and `end` is computed visibly in `reserve`. A's `_time_window` hides that simple addition, takes the whole request and carries leftover intermediates such as `duration`. B's costs are some extra navigation through the small `_is_free` and `_overlaps` helpers, and a tuple-building comprehension whose sort priority (smallest capacity, then name) is implicit in both versions. A is more linear, but its mixed loop is harder to scan and change than B's named predicates.

Risk reported by the judge — none

## Ranges · guided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
reserve
Plan 1
Lines 2-7: (request) -> validate in order, preserving exceptions
Lines 9-13: (request) -> end, offset
```

```python
def _validate(request):
    if not request["member"]:
        raise ValueError("member required")
    if request["minutes"] <= 0:
        raise ValueError("duration must be positive")
    if request["guests"] < 1:
        raise ValueError("empty group")


def _time_span(request):
    hours, minutes = request["start"].split(":")
    start = int(hours) * 60 + int(minutes)
    end = start + request["minutes"]
    return start, end


def reserve(request, schedule, save):
    _validate(request)
    start, end = _time_span(request)

    choices = []
    for room in schedule:
        if room["capacity"] < request["guests"]:
            continue

        overlaps = any(
            left < end and start < right
            for left, right in room["occupied"]
        )
        if not overlaps:
            choices.append((room["capacity"], room["name"]))

    if not choices:
        return None

    _, selected = min(choices)
    save(request["member"], selected, start, end)
    return selected
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **guided**.

Both keep `reserve` linear with the same `_validate` helper, and both show the key decisions at or near the entry point. In B, `_time_span` turns the request into `start` and `end` in one step, and the room filter stays visible in `reserve`: the capacity check, then the half-open overlap test `left < end and start < right`, then the `(capacity, name)` tuple that makes `min` pick the smallest room, with ties broken by name. To change whether back-to-back bookings are allowed, you edit that expression directly in `reserve`. In A, the same rule sits three calls deep (`_candidate_rooms`, then `_is_free`, then `_overlaps`), and `offset`/`end` are passed through each layer. `_overlaps` takes four positional numbers whose pairing is easy to confuse, and `_candidate_rooms` mixes capacity and availability filtering behind a name that does not say either. A's names `_is_free` and `_parse_start` are clear, and its comprehension is compact, but the extra navigation outweighs that. B's main cost is a slightly busier loop with a `continue` and a multiline `any`.

Risk reported by the judge — none

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **guided**.

Both versions share the same `_validate`, and both let you find the main rules quickly. A keeps the operation readable in one pass from `reserve`: validate, compute the span with `_time_span` (which returns both start and end), filter rooms by capacity and then overlap, pick with `min`, and save. The overlap rule sits inline as `overlaps = any(left < end and start < right ...)`, where the named result conveys the intent, so changing whether back-to-back bookings conflict is a direct edit inside `reserve`. B's `reserve` is shorter and `_candidate_rooms` is a reasonable unit. However, checking the same rule means following `_candidate_rooms` to `_is_free` to `_overlaps`, passing `offset` and `end` through each layer. `_overlaps` also takes four positional numbers whose names `left` and `right` do not say which interval is which. B's `_parse_start` is slightly narrower than A's `_time_span`, and its end calculation is visible at the entry point, but this does not offset the extra navigation. The advantage for A is modest.

Risk reported by the judge — No behavioral difference from the original is apparent in either version. Both inherit the original's limits: the start time is not range-checked (for example, "25:99" is accepted), end times can run past midnight, and ties on capacity are broken by room name.
