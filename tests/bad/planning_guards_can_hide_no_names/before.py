"""Guards can hide no names.

Check the split planner without calling a model.
"""


def reserve(request, schedule, save):
    if not request["member"]:
        raise ValueError("member required")
    if request["minutes"] <= 0:
        raise ValueError("duration must be positive")
    if request["guests"] < 1:
        raise ValueError("empty group")

    raw = request["start"]
    hours, minutes = raw.split(":")
    offset = int(hours) * 60 + int(minutes)
    duration = request["minutes"]
    end = offset + duration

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

    if not choices:
        return None
    _, selected = min(choices)
    save(request["member"], selected, offset, end)
    return selected
