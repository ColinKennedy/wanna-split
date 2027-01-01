"""No group for unrelated or partly shared writes.

One unpacked value can supply a whole family of related field writes.

``Was`` compares with ``Builder`` in
bad/fields_keep_all_dependent_writes_together_and_stop_before_the_next_field.

``Was`` compares with ``update`` in
bad/fields_the_source_and_object_can_be_different_inputs.
"""


# Was: self.settings.green = float(green)
# Now: self.preview.green = float(green)
class Builder:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.preview.green = float(green)
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint = blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()


# Was: self.settings.green = float(green)
# Now: self.settings.red = float(green)
class Builder_2:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.settings.red = float(green)
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint = blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()


# Was: self.settings.green = float(green)
# Now: self.settings.green = default_green()
class Builder_3:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.settings.green = default_green()
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint = blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()


# Now: notify()
class Builder_4:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.settings.green = float(green)
        notify()
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint = blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()


# Was: self.settings.green = float(green)
# Now: self.settings.green = float(previous := green)
class Builder_5:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.settings.green = float(previous := green)
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint = blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()


class Builder_6:
    def prepare(self, size):
        self.settings().size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings().red = float(red)
        self.settings().green = float(green)
        self.settings().blue = float(blue)
        self.settings().color = combine(red, green, blue)

        self.settings().tint = blend(
            foreground=red, background=green,
        )
        self.settings().scale = self.screen.scale()


# Was: self.settings.tint = blend(
# Now: self.settings.tint += blend(
class Builder_7:
    def prepare(self, size):
        self.settings.size = size
        self.refresh()
        red, green, blue = channels(self.color)
        self.settings.red = float(red)
        self.settings.green = float(green)
        self.settings.blue = float(blue)
        self.settings.color = combine(red, green, blue)

        self.settings.tint += blend(
            foreground=red, background=green,
        )
        self.settings.scale = self.screen.scale()


# Now: notify(red)
class Builder_8:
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
        notify(red)


# Was: clock.elapsed = hour * 60 + minute
# Now: clock.elapsed = hour + hour
def update(clock, encoded):
    check_timezone(clock)
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour + hour


# Was: clock.elapsed = hour * 60 + minute
# Now: clock.elapsed = [hour for hour in minute]
def update_2(clock, encoded):
    check_timezone(clock)
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = [hour for hour in minute]


# Was: hour, minute = unpack(encoded)
# Now: hour, minute, second = unpack(encoded)
def update_3(clock, encoded):
    check_timezone(clock)
    hour, minute, second = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute


# Was: hour, minute = unpack(encoded)
# Now: hour, minute = encoded
def update_4(clock, encoded):
    check_timezone(clock)
    hour, minute = encoded
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute


# Was: clock.minute = minute
# Now: clock.minute = 0
def update_5(clock, encoded):
    check_timezone(clock)
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = 0
    clock.elapsed = hour * 60 + minute


# Now: return minute
def update_6(clock, encoded):
    check_timezone(clock)
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute
    return minute
