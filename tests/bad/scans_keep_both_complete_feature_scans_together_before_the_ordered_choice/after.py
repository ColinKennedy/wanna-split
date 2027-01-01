"""Keep both complete feature scans together before the ordered choice.

Complete scans can hide local decisions while leaving the caller's next step
visible.
"""


def start(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide, basic = _lines_12_19(camera)
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# WS213
def _lines_12_19(camera):
    wide = True
    for feature in ['zoom', 'tilt', 'pan']:
        if not supports(camera, feature):
            wide = False
    basic = True
    for feature in ['zoom', 'pan']:
        if not supports(camera, feature):
            basic = False
    return (wide, basic)


# Was: for feature in ['zoom', 'pan']:
# Now: for feature in ('zoom', 'pan'):
def start_2(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide, basic = _lines_34_41(camera)
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# WS213
def _lines_34_41(camera):
    wide = True
    for feature in ['zoom', 'tilt', 'pan']:
        if not supports(camera, feature):
            wide = False
    basic = True
    for feature in ('zoom', 'pan'):
        if not supports(camera, feature):
            basic = False
    return (wide, basic)


def start_3(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide, basic = _lines_54_61(camera)
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# WS213
def _lines_54_61(camera):
    wide = False
    for feature in ['zoom', 'tilt', 'pan']:
        if supports(camera, feature):
            wide = True
    basic = False
    for feature in ['zoom', 'pan']:
        if supports(camera, feature):
            basic = True
    return (wide, basic)
