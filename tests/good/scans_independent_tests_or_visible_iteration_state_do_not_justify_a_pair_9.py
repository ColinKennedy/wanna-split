"""Independent tests or visible iteration state do not justify a pair.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``start`` in
bad/scans_keep_both_complete_feature_scans_together_before_the_ordered_choice.
"""


# Was: enable(camera, live)
# Now: enable(camera, live, feature)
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
            enable(camera, live, feature)
        elif basic:
            enable(camera, standby)
        else:
            raise Unsupported(camera)
