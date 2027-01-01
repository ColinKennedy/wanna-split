"""A sort key must be local and the whole loop must consume the selection.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``show`` in
bad/scans_the_heading_stays_in_the_caller_when_the_selected_rows_have_their_own_display.
"""


# Was: def show(self, stream, album, colors, requested):
# Now: def show(self, stream, album, colors, requested, sorted):
def show(self, stream, album, colors, requested, sorted):
    stream.title(album.title)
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
        self.preview(stream, song, colors)


# Was: tracks = sorted(tracks, key=lambda track: track.title)
# Now: tracks = sorted(tracks, key=lambda track: requested.title)
def show_2(self, stream, album, colors, requested):
    stream.title(album.title)
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.tracks
        tracks = sorted(tracks, key=lambda track: requested.title)
    marker = '-'
    count = len(tracks)
    for i, song in enumerate(tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + song.name
        self.write(stream, caption)
        self.preview(stream, song, colors)


# Was: tracks = sorted(tracks, key=lambda track: track.title)
# Now: tracks = sorted(tracks, key=lambda track=other: track.title)
def show_3(self, stream, album, colors, requested):
    stream.title(album.title)
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.tracks
        tracks = sorted(tracks, key=lambda track=other: track.title)
    marker = '-'
    count = len(tracks)
    for i, song in enumerate(tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + song.name
        self.write(stream, caption)
        self.preview(stream, song, colors)


# Was: tracks = sorted(tracks, key=lambda track: track.title)
# Now: tracks = sorted(tracks, key=lambda track: track.title())
def show_4(self, stream, album, colors, requested):
    stream.title(album.title)
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.tracks
        tracks = sorted(tracks, key=lambda track: track.title())
    marker = '-'
    count = len(tracks)
    for i, song in enumerate(tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + song.name
        self.write(stream, caption)
        self.preview(stream, song, colors)


# Was: tracks = album.tracks
# Now: tracks = album.all
def show_5(self, stream, album, colors, requested):
    stream.title(album.title)
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.all
        tracks = sorted(tracks, key=lambda track: track.title)
    marker = '-'
    count = len(tracks)
    for i, song in enumerate(tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + song.name
        self.write(stream, caption)
        self.preview(stream, song, colors)


# Was: for i, song in enumerate(tracks, 1):
# Now: for i, song in enumerate(album.tracks, 1):
def show_6(self, stream, album, colors, requested):
    stream.title(album.title)
    if requested:
        tracks = [t for t in album.tracks if t.genre == requested]
    else:
        tracks = album.tracks
        tracks = sorted(tracks, key=lambda track: track.title)
    marker = '-'
    count = len(tracks)
    for i, song in enumerate(album.tracks, 1):
        if i == count:
            marker = '+'
        caption = marker + song.name
        self.write(stream, caption)
        self.preview(stream, song, colors)


# Was: self.preview(stream, song, colors)
# Now: another.preview(stream, song, colors)
def show_7(self, stream, album, colors, requested):
    stream.title(album.title)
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
        another.preview(stream, song, colors)


# Was: caption = marker + song.name
# Now: caption = colors.pop()
def show_8(self, stream, album, colors, requested):
    stream.title(album.title)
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
        caption = colors.pop()
        self.write(stream, caption)
        self.preview(stream, song, colors)


def show_9(self, stream, album, colors, requested):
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


# Was: self.preview(stream, song, colors)
# Now: self.preview(stream, marker, colors)
def show_10(self, stream, album, colors, requested):
    stream.title(album.title)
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
        self.preview(stream, marker, colors)
