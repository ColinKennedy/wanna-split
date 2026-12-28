"""Move imports so that packages are removed, added, both or neither.

Every write goes through a fake, and one scenario cannot write at all.
"""

import posixpath
import types
import typing
from unittest import mock


class _Requirement(typing.NamedTuple):
    """A Rez requirement, which prints as its request."""

    name: str
    version: str

    def __str__(self):
        """Write the request the way a package definition does."""
        return f"{self.name}-{self.version}"


class _Scenario(typing.NamedTuple):
    """What the imports look like afterwards, and the options of the caller."""

    imports: tuple[str, ...]
    overwritten: bool = True
    bump: bool = True
    force: bool = False
    requires: tuple[_Requirement, ...] | None = (_Requirement("old", "1"),)
    version: str = "1.0.0"
    is_locked: bool = False


_DEPRECATE = (
    (_Requirement("old", "1"), ("old.module",)),
    (_Requirement("older", "3"), ("older.module", "older.other")),
)
_REQUIREMENTS = (
    (_Requirement("new", "2"), ["new.module"]),
    (_Requirement("newer", "4"), ["newer.module"]),
)
_BOTH = (_Requirement("new", "1"), _Requirement("old", "1"))
SCENARIOS = (
    _Scenario((), overwritten=False),
    _Scenario(("new.module",)),
    _Scenario(("new.module", "newer.module", "old.module", "older.other")),
    _Scenario(("old.module", "older.module")),
    _Scenario(("unrelated",)),
    _Scenario(("new.module",), bump=False),
    _Scenario(("new.module",), version=""),
    _Scenario(("new.module",), is_locked=True),
    _Scenario(("old.module", "older.module", "new.module"), is_locked=True),
    _Scenario(("old.module",), overwritten=False, force=True, requires=_BOTH),
    _Scenario(("new.module",), force=True, requires=_BOTH),
    _Scenario(("new.module",), force=True, requires=None),
)


def _edit(verb):
    """Describe an edit in the text of the package itself."""
    return lambda name, packages, code: f"{code}\n{verb} {name} {sorted(packages)}"


def prepare(events, scenario):
    """Keep a package if any of its namespaces is still imported."""
    configuration = types.SimpleNamespace(
        aliases=True,
        continue_on_syntax_error=False,
        namespaces=(("old.module", "new.module"),),
        partial_matches=False,
        paths=("/packages/tool/1.0.0/python/tool.py",),
        types=("import",),
    )
    package = types.SimpleNamespace(
        filepath="/packages/tool/1.0.0/package.py",
        requires=scenario.requires,
        version=scenario.version,
    )
    events.move_break_api.move_imports.return_value = (
        configuration.paths if scenario.overwritten else ()
    )
    events.dependency_analyzer.get_imported_namespaces.return_value = [
        mock.Mock(**{"get_namespace.return_value": name}) for name in scenario.imports
    ]
    events.is_package_needed.side_effect = lambda names, imported: any(
        name in imported for name in names
    )
    events.api.remove_from_attribute.side_effect = _edit("remove")
    events.api.add_to_attribute.side_effect = _edit("add")
    events.open = mock.MagicMock()
    reader = events.open.return_value.__enter__.return_value
    reader.read.return_value = 'name = "tool"'
    events.make_path_writable = mock.MagicMock()
    events.open_file_for_write = mock.MagicMock()
    if scenario.is_locked:
        events.open_file_for_write.side_effect = OSError("read only")
    arguments = (
        package,
        configuration,
        _DEPRECATE,
        _REQUIREMENTS,
        scenario.bump,
        scenario.force,
    )
    return arguments, {
        "_is_package_needed": events.is_package_needed,
        "api": events.api,
        "dependency_analyzer": events.dependency_analyzer,
        "filesystem": types.SimpleNamespace(
            make_path_writable=events.make_path_writable
        ),
        "move_break_api": events.move_break_api,
        "open": events.open,
        "os": types.SimpleNamespace(path=posixpath),
        "rez_bump_api": events.rez_bump_api,
        "serialise": types.SimpleNamespace(
            open_file_for_write=events.open_file_for_write
        ),
    }
