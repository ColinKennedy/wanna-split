"""Bump a package whose builds, tests and bump succeed or fail on their own."""

import collections
import contextlib
import types
import typing

_Results = collections.namedtuple(
    "_Results", "pre_bump_build pre_bump_test post_bump_build post_bump_test"
)


class _Scenario(typing.NamedTuple):
    """The error of each step, in the order they run. ``None`` is a success."""

    builds: tuple = (None, None)
    tests: tuple = ("Succeeded", "Has fails")
    bump: Exception | None = None


SCENARIOS = (
    _Scenario(),
    _Scenario(builds=(RuntimeError("before"), None)),
    _Scenario(builds=(None, RuntimeError("after"))),
    _Scenario(builds=(RuntimeError("before"), OSError("after"))),
    _Scenario(builds=(OSError("unexpected"), None)),
    _Scenario(bump=ValueError("cannot bump")),
    _Scenario(builds=(RuntimeError("before"), None), bump=OSError("read-only")),
    _Scenario(tests=(ValueError("first run"), "Succeeded")),
    _Scenario(tests=("Succeeded", ValueError("second run"))),
)


def prepare(events, scenario):
    """Record when the working directory is kept, to catch work outside of it."""

    @contextlib.contextmanager
    def keep_cwd(directory):
        events.enter(directory)
        try:
            yield
        finally:
            events.leave(directory)

    events.mkdtemp.side_effect = "/temporary/{suffix}".format
    events.build.side_effect = scenario.builds
    events.run_rez_test.side_effect = scenario.tests
    events.bump.side_effect = (
        scenario.bump or types.SimpleNamespace(name="foo", version="2.0.0"),
    )
    package = types.SimpleNamespace(name="foo", version="1.0.0")
    arguments = types.SimpleNamespace(
        additional_paths=("/packages",), new="major", packages=("bar-2",)
    )
    base = type("RezShellCommand", (), {"_bump": staticmethod(events.bump)})
    return (package, arguments), {
        "command": types.SimpleNamespace(RezShellCommand=base),
        "creator": types.SimpleNamespace(build=events.build),
        "os": types.SimpleNamespace(getcwd=lambda: "/work"),
        "tempfile": types.SimpleNamespace(mkdtemp=events.mkdtemp),
        "wrapping": types.SimpleNamespace(keep_cwd=keep_cwd),
        "_LOGGER": events.logger,
        "_Results": _Results,
        "_run_rez_test": events.run_rez_test,
    }
