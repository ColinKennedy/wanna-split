"""Run the example. The Rust tests compare what each version logs."""

import os
from types import SimpleNamespace as Space

FILE_OR_DIR = "file_or_dir"
sys = Space(version_info=(3, 11))

class Options:
    def parse_known_args(self, args, namespace):
        log("parse", args, namespace)
        if "--empty" in args:
            return Space(), []
        return Space(file_or_dir=args[:1]), args[1:]

def call(*args):
    parser = Parser()
    parser.optparser = Options()
    return parser.parse_known_and_unknown_args(args)

CALLS = [
    lambda: call("a", "-x", "b"),
    lambda: call("a"),
    lambda: call("--empty"),
    lambda: call(3),
]
