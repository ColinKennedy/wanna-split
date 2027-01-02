"""A sort key must be local and the whole loop must consume the selection.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``show`` in
bad/scans_the_heading_stays_in_the_caller_when_the_selected_rows_have_their_own_display.
"""


def show(self, stream, album, colors, requested):
    stream.title(album.title)
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.tracks
        tracks = sorted(tracks, key=lambda track: track.title)
    marker = '-'
    count = len(tracks)
    for i, album.current in enumerate(tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + album.current.name
        self.write(stream, caption)
        self.preview(stream, marker, album.current, colors)
