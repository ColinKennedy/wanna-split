"""Run the example. The Rust tests compare what each version logs."""

import re
from types import SimpleNamespace as Space

class Wheel:
    def __init__(self, filename):
        log("wheel", filename)
        self.filename = filename
        self.build_tag = None if filename == "plain" else filename

    def is_supported_by_environment(self, env):
        log("supported")
        return self.filename != "old"

    def get_minimum_supported_index(self, tags):
        log("index", tags)
        return tags.index("b")

def call(filename, is_wheel=True):
    chooser = Chooser()
    chooser._env = Space(supported_tags=["a", "b", "c"])
    chooser._is_link_hash_allowed_for_package = lambda link, package: log("hash") or True
    link = Space(is_wheel=is_wheel, filename=filename, yanked=False)
    return chooser._sort_key(Space(version=7), link)

CALLS = [
    lambda: call("plain"),
    lambda: call("12abc"),
    lambda: call("source", is_wheel=False),
    lambda: call("old"),
    lambda: call("abc"),
]
