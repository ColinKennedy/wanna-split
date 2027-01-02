"""Keep all dependent writes together and stop before the next field.

One unpacked value can supply a whole family of related field writes.
"""


class Builder:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.settings.green = float(green)
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint = blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()
