"""Independent tests or visible iteration state do not justify a pair.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``start`` in
bad/scans_keep_both_complete_feature_scans_together_before_the_ordered_choice.
"""


# Was: if not supports(camera, feature):
# Now: if not expects(camera, feature):
def start(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not expects(camera, feature):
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


# Was: if not supports(camera, feature):
# Now: if not supports(live, feature):
def start_2(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(live, feature):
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
# Now: for feature in required(camera):
def start_3(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
        basic = True
        for feature in required(camera):
            if not supports(camera, feature):
                basic = False
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# Was: for feature in ['zoom', 'pan']:
# Now: for feature in ['zoom', 'tilt', 'pan']:
def start_4(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
        basic = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                basic = False
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# Was: basic = False
# Now: basic = True
def start_5(cameras):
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
                basic = True
        if wide:
            enable(camera, live)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# Now: break
def start_6(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
                break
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


# Now: camera.reset()
def start_7(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True
        for feature in ['zoom', 'tilt', 'pan']:
            if not supports(camera, feature):
                wide = False
                camera.reset()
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


# Was: elif basic:
# Now: elif available and basic:
def start_8(cameras):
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
        elif available and basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# Was: enable(camera, live)
# Now: enable(camera, live, feature)
def start_9(cameras):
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
            enable(camera, live, feature)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)


# Was: wide = True
# Now: wide = True; log(camera)
def start_10(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    for camera in cameras:
        wide = True; log(camera)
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


def start_11(cameras):
    live = list(LIVE)
    standby = list(STANDBY)
    camera = cameras[0]
    try:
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
    except OSError:
        warn(wide)
