"""No group for unrelated or partly shared writes.

One unpacked value can supply a whole family of related field writes.

``Was`` compares with ``Builder`` in
bad/fields_keep_all_dependent_writes_together_and_stop_before_the_next_field.

``Was`` compares with ``update`` in
bad/fields_the_source_and_object_can_be_different_inputs.
"""


# Was: self.settings.green = float(green)
# Now: self.settings.green = float(previous := green)
class Builder:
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
