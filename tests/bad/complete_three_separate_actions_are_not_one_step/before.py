"""Three separate actions are not one step.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.
"""


def show(item):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    raw = item.code
    emit(raw.strip())
    name = item.name
    if name:
        emit(name.strip())
    return check(item)


def show_2(item):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    raw = item.code
    emit(raw.strip())
    name = item.name
    if name:
        emit(name.strip())
    size = item.size
    if size:
        emit(size.real)
    return check(item)
