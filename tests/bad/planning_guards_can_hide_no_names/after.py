"""Guards can hide no names.

Check the split planner without calling a model.
"""


def reserve(request, schedule, save):
    _lines_8_13(request)

    end, offset = _lines_15_19(request)

    choices = _lines_21_30(end, offset, request, schedule)

    if not choices:
        return None
    _, selected = min(choices)
    save(request["member"], selected, offset, end)
    return selected


# WS204
def _lines_8_13(request):
    if not request["member"]:
        raise ValueError("member required")
    if request["minutes"] <= 0:
        raise ValueError("duration must be positive")
    if request["guests"] < 1:
        raise ValueError("empty group")


# WS213
def _lines_15_19(request):
    raw = request["start"]
    hours, minutes = raw.split(":")
    offset = int(hours) * 60 + int(minutes)
    duration = request["minutes"]
    end = offset + duration
    return (end, offset)


# WS201
def _lines_21_30(end, offset, request, schedule):
    choices = []
    for room in schedule:
        if room["capacity"] < request["guests"]:
            continue
        slots = room["occupied"]
        for left, right in slots:
            if left < end and offset < right:
                break
        else:
            choices.append((room["capacity"], room["name"]))
    return choices
