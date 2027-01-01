"""Keep both complete feature scans together before the ordered choice.

Complete scans can hide local decisions while leaving the caller's next step
visible.
"""


def start(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
        basic = True
        for feature in ['zoom', 'pan']:
            if not supports(camera, feature):
                basic = False
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# Was: for feature in ['zoom', 'pan']:
# Now: for feature in ('zoom', 'pan'):
def start_2(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
        basic = True
        for feature in ('zoom', 'pan'):
            if not supports(camera, feature):
                basic = False
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


def start_3(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = False
        for feature in ['zoom', 'tilt', 'pan']:
            if supports(camera, feature):
                wide = True
        basic = False
        for feature in ['zoom', 'pan']:
            if supports(camera, feature):
                basic = True
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)
