"""The heading stays in the caller when the selected rows have their own display.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``show`` in
bad/scans_the_heading_stays_in_the_caller_when_the_selected_rows_have_their_own_display.
"""


# Was: def show(self, stream, album, colors, requested):
# Was: self.preview(stream, song, colors)
# Now: def show(self, stream, album, requested):
# Now: self.preview(stream, song)
def show_2(self, stream, album, requested):
    stream.title(album.title)
    _lines_17_29(album, requested, self, stream)


# WS208
def _lines_17_29(album, requested, self, stream):
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.tracks
        tracks = sorted(tracks, key=lambda track: track.title)
    marker = '-'
    count = len(tracks)
    for i, song in enumerate(tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + song.name
        self.write(stream, caption)
        self.preview(stream, song)
