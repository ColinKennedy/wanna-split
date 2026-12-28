"""Ask for the URL of released, local, symlinked and unusable packages."""

import types
import typing


class InvalidGitRepositoryError(Exception):
    """What GitPython raises for a folder outside of any repository."""


class InvalidPackage(Exception):
    """A package which cannot have a repository."""


class NoGitRepository(Exception):
    """A package whose files were never in a repository."""


class NoRepositoryRemote(Exception):
    """A repository which was never pushed."""


class _Scenario(typing.NamedTuple):
    """One package. ``local`` and ``linked`` are remotes, or errors to raise."""

    package: types.SimpleNamespace
    root: str = "/packages/foo"
    local: object = types.SimpleNamespace(origin=types.SimpleNamespace(urls=("local",)))
    linked: object = types.SimpleNamespace(
        origin=types.SimpleNamespace(urls=("linked", "mirror"))
    )


_RELEASED = types.SimpleNamespace(revision={"push_url": "released"})
_OUTSIDE = InvalidGitRepositoryError("/packages/foo")
_UNRELEASED = types.SimpleNamespace(revision=None)

SCENARIOS = (
    _Scenario(_RELEASED),
    _Scenario(types.SimpleNamespace(revision={"push_url": ""})),
    _Scenario(types.SimpleNamespace(revision={})),
    _Scenario(types.SimpleNamespace()),
    _Scenario(_UNRELEASED),
    _Scenario(_UNRELEASED, root=""),
    _Scenario(_UNRELEASED, local=PermissionError("denied")),
    _Scenario(_UNRELEASED, local=_OUTSIDE),
    _Scenario(_UNRELEASED, local=_OUTSIDE, linked=RuntimeError("no symlinks")),
    _Scenario(_UNRELEASED, local=_OUTSIDE, linked=_OUTSIDE),
    _Scenario(_UNRELEASED, local=_OUTSIDE, linked=OSError("broken link")),
    _Scenario(_UNRELEASED, local=types.SimpleNamespace()),
    _Scenario(
        _UNRELEASED,
        local=types.SimpleNamespace(origin=types.SimpleNamespace(urls=())),
    ),
)


def _open_repository(remotes):
    """Give the result of one lookup, or the error to raise instead of it."""
    if isinstance(remotes, Exception):
        return (remotes,)
    return (types.SimpleNamespace(remotes=remotes),)


def prepare(events, scenario):
    """Look for a repository around the package first and behind its symlinks second."""
    events.get_package_root.return_value = scenario.root
    events.Repo.side_effect = _open_repository(scenario.local)
    events.guess.side_effect = _open_repository(scenario.linked)
    return (scenario.package,), {
        "exc": types.SimpleNamespace(
            InvalidGitRepositoryError=InvalidGitRepositoryError
        ),
        "exceptions": types.SimpleNamespace(
            InvalidPackage=InvalidPackage,
            NoGitRepository=NoGitRepository,
            NoRepositoryRemote=NoRepositoryRemote,
        ),
        "finder": types.SimpleNamespace(get_package_root=events.get_package_root),
        "git": types.SimpleNamespace(Repo=events.Repo),
        "_guess_repository_from_symlinks": events.guess,
    }
