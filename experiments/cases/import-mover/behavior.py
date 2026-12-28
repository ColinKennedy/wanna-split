"""Parse real command lines, both good ones and one for each complaint.

``argparse`` is real, but it raises its messages instead of printing them. The
last argument is the command for ``move_break``. Here it is a list of
``old:new`` namespaces.
"""

import argparse
import collections
import posixpath
import shlex
import types


class _InvalidDirectory(Exception):
    """Stands in for the error about a folder that is not a package."""


class _InvalidInput(Exception):
    """Stands in for the error about flags that make no sense."""


class _MissingDirectory(Exception):
    """Stands in for the error about a folder that does not exist."""


class _MissingNamespaces(Exception):
    """Stands in for the error about an import that no package provides."""


class _Parser(argparse.ArgumentParser):
    """Raise the text that a real parser prints before it exits."""

    def error(self, message):
        """Report bad input."""
        raise ValueError(message)

    def print_help(self, file=None):
        """Report every option along with its description."""
        raise ValueError(self.format_help())


_GOOD = ("-r", "'new-2,new.a'", "-d", "old-1,old.a,old.b", '"old.a:new.a"')
_DIRECTORIES = ("/work", "/work/empty", "/work/tool", "/packages/tool")
SCENARIOS = (
    (),
    ("--help",),
    ("--no-bump", "--force-requirements-bump", *_GOOD),
    ("-r", "new-2", "-d", "old-1,old.a", "old.a:new.a"),
    ("-r", "new-2,new.a", "-d", "old-1", "old.a:new.a"),
    ("-p", "missing", *_GOOD),
    ("-p", "empty", *_GOOD),
    ("-r", "new-2,new.a", "-d", "old-1,old.a", "old.a:new.a old.c:new.a old.b:new.a"),
    ("-r", "new-2,new.a", "-d", "old-1,old.a", "old.a:new.a old.a:new.b"),
    ("-r", "new-2,new.a", "-d", "old-1,old.a", "old.b:new.b"),
    _GOOD,
    ("-p", "../work/tool", "--force-requirements-bump", *_GOOD),
    (
        "--package-directory='/packages/tool'",
        "--no-bump",
        "-r",
        "new-2, new.a",
        "-r",
        "newer-1,newer.a",
        "-r",
        "new-2,new.b",
        "-d",
        "old-1,old.a",
        "-d",
        "older-1,older.a,older.b",
        "old.a:new.b older.b:newer.a",
    ),
)


def _clean(item):
    """Strip one level of quotes."""
    return shlex.split(item)[0]


def _split(text):
    """Separate a package from its namespaces."""
    return [part.strip() for part in text.split(",") if part.strip()]


def _parse_command(tokens):
    """Read ``old:new`` pairs in place of the options of ``move_break``."""
    return types.SimpleNamespace(
        namespaces=[tuple(token.split(":")) for token in tokens]
    )


def prepare(events, scenario):
    """Run from ``/work``, where ``empty`` is a folder without a package."""
    events.clean.side_effect = _clean
    events.clean_items.side_effect = lambda items: [
        " ".join(shlex.split(item)) for item in items
    ]
    events.split.side_effect = _split
    events.Requirement.side_effect = str
    events.getcwd.return_value = "/work"
    events.isdir.side_effect = _DIRECTORIES.__contains__
    events.finder.get_nearest_rez_package.side_effect = lambda directory: (
        None if directory.endswith("empty") else f"package of {directory}"
    )
    events.cli.parse_arguments.side_effect = _parse_command
    events.replacer.is_matching_namespace.side_effect = lambda namespace, options: (
        namespace in options
    )
    path = types.SimpleNamespace(
        isabs=posixpath.isabs,
        isdir=events.isdir,
        join=posixpath.join,
        normpath=posixpath.normpath,
    )
    return (scenario,), {
        "_clean": events.clean,
        "_clean_items": events.clean_items,
        "_split_package_and_namespaces": events.split,
        "argparse": types.SimpleNamespace(ArgumentParser=_Parser),
        "cli": events.cli,
        "collections": collections,
        "exception": types.SimpleNamespace(
            InvalidDirectory=_InvalidDirectory,
            InvalidInput=_InvalidInput,
            MissingDirectory=_MissingDirectory,
            MissingNamespaces=_MissingNamespaces,
        ),
        "finder": events.finder,
        "os": types.SimpleNamespace(getcwd=events.getcwd, path=path),
        "replacer": events.replacer,
        "requirement": types.SimpleNamespace(Requirement=events.Requirement),
        "shlex": shlex,
    }
