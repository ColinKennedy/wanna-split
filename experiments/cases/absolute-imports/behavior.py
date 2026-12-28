"""Resolve absolute and relative imports from one file, at several depths.

The caller already skips absolute imports, so the helper's own check for them
only matters when the two disagree. ``odd`` is a name that they disagree about.
"""

import copy
import dataclasses
import posixpath
import types


@dataclasses.dataclass
class _Module:
    """An import that can be renamed, like the one in the original."""

    namespace: str

    def get_namespace(self):
        """Give the dotted name."""
        return self.namespace

    def set_from_namespace(self, namespace):
        """Replace the dotted name."""
        self.namespace = namespace


SCENARIOS = (
    (),
    ("os.path", "tool.core"),
    ("..core.parser", "os", ".sibling", "...other"),
    ("odd", ".sibling"),
    (".sibling", ".....outside", "os"),
)


def _find_root(path):
    """Read the namespace from the path and refuse to leave the import root."""
    root, _, inside = path.partition("/python/")
    if not inside:
        raise RuntimeError(f"No root path could be found to {root}")
    return inside.replace("/", ".")


def prepare(events, scenario):
    """Import everything from the same file, three folders deep."""
    events.is_relative_namespace.side_effect = lambda namespace: (
        namespace == "odd" or namespace.startswith(".")
    )
    events.find_root.side_effect = _find_root
    modules = tuple(_Module(namespace) for namespace in scenario)
    return (modules, "/tool/python/tool/core/plugins/parser.py"), {
        "_find_first_pythonpath_root_namespace": events.find_root,
        "_is_relative_namespace": events.is_relative_namespace,
        "copy": copy,
        "os": types.SimpleNamespace(path=posixpath),
    }
