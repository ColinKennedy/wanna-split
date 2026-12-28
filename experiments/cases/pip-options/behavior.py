"""Compare the help text of every parser, then parse good and bad command lines.

``argparse`` is real, but it raises its messages instead of printing them.
"""

import argparse
import types


class _Parser(argparse.ArgumentParser):
    """Raise the text that a real parser prints before it exits."""

    def error(self, message):
        """Report bad input."""
        raise ValueError(message)

    def print_help(self, file=None):
        """Report every option along with its description."""
        raise ValueError(self.format_help())


_REQUIRED = ("six", "--install-directory", "/packages", "--python-version", "3.9")
SCENARIOS = (
    (),
    ("--help",),
    ("install", "--help"),
    ("build-from-source", "--help"),
    ("unknown",),
    ("install", "six"),
    ("install", *_REQUIRED),
    (
        "install",
        *_REQUIRED,
        "--tar-directory",
        "/archives",
        "--hashed-variants",
        "--no-make-folders",
        "--keep-temporary-files",
        "--no-dependencies",
        "--quiet",
        "--verbose",
    ),
    ("build-from-source",),
    (
        "build-from-source",
        "--build-directory",
        "/build",
        "--install-directory",
        "/packages",
        "--verbose",
    ),
    ("build-from-source", "--quiet"),
)


def prepare(events, scenario):
    """Add ``--verbose`` for real, to see which parsers received it."""
    events.add_verbose_argument.side_effect = lambda parser: parser.add_argument(
        "--verbose", action="store_true"
    )
    return (scenario,), {
        "_NOT_SET": "<not set>",
        "_add_verbose_argument": events.add_verbose_argument,
        "_build_from_source": events.build_from_source,
        "_install": events.install,
        "argparse": types.SimpleNamespace(ArgumentParser=_Parser),
    }
