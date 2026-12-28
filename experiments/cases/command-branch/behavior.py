"""Push to branches that are free or taken, with every way for a push to fail."""

import collections.abc
import contextlib
import dataclasses
import io
import textwrap
import types


class _GitCommandError(Exception):
    """Git finished with an exit code or an HTTP status that is not a success."""

    def __init__(self, status):
        super().__init__(status)
        self.status = status


class _UnprocessableEntity(Exception):
    """GitHub understood the pull request and refused it."""


class _ConnectionError(Exception):
    """GitHub never answered."""


@dataclasses.dataclass(frozen=True)
class _Head:
    """A new branch. Error messages print it, so it hides its fake."""

    name: str
    checkout: collections.abc.Callable = dataclasses.field(repr=False)


@dataclasses.dataclass(frozen=True)
class _Scenario:
    """The state of the repository and what goes wrong along the way."""

    branches: tuple[str, ...] = ("main",)
    name: str = "update"
    reviewers: tuple[str, ...] = ()
    has_adapter: bool = True
    push_error: Exception | None = None
    stdout: str = ""
    stderr: str = ""
    request_error: Exception | None = None


SCENARIOS = (
    _Scenario(),
    _Scenario(branches=()),
    _Scenario(branches=("main", "update_foo"), reviewers=("someone",)),
    _Scenario(branches=("update_foo_2", "update_foo", "update_foo_1")),
    _Scenario(name="{package.name}_update", branches=("foo_update",)),
    _Scenario(has_adapter=False),
    _Scenario(push_error=_GitCommandError(128)),
    _Scenario(push_error=_GitCommandError(500)),
    _Scenario(push_error=_GitCommandError(403)),
    _Scenario(push_error=OSError("no git")),
    _Scenario(stdout="error: failed to push some refs to origin"),
    _Scenario(stderr="rejected"),
    _Scenario(request_error=_UnprocessableEntity("no access")),
    _Scenario(request_error=_ConnectionError("aborted")),
    _Scenario(request_error=ValueError("bad title")),
)


def prepare(events, scenario):
    """Keep the repository in memory and record what happens to it, in order."""

    @contextlib.contextmanager
    def _reset_repository_state(repository, branch):
        events.save(repository, branch)
        try:
            yield
        finally:
            events.restore(repository, branch)

    def _create_head(name):
        return _Head(name, events.checkout)

    repository = events.repository
    repository.active_branch = types.SimpleNamespace(name="main")
    repository.branches = tuple(
        types.SimpleNamespace(name=name) for name in scenario.branches
    )
    repository.create_head.side_effect = _create_head
    repository.remote.return_value.push.side_effect = scenario.push_error
    events.rez_git.get_repository.return_value = repository
    events.rez_git.get_repository_url_from_repository.return_value = "git@host:foo"
    events.adapter.create_pull_request.side_effect = scenario.request_error
    events.git_registry.get_remote_adapter.return_value = (
        events.adapter if scenario.has_adapter else None
    )
    pipes = io.StringIO(scenario.stdout), io.StringIO(scenario.stderr)
    events.pipes.return_value = contextlib.nullcontext(pipes)
    configuration = types.SimpleNamespace(
        assignee="someone",
        command="echo hello",
        pull_request_name=scenario.name,
        ssl_no_verify=True,
        token="token",
    )

    class _BaseCommand:
        """Holds the one-line helper that stays a call."""

        _get_commit_message = staticmethod('Updated "{}".'.format)

    package = types.SimpleNamespace(name="foo")
    return (package, configuration, "users.json", scenario.reviewers), {
        "_LOGGER": events.logger,
        "_reset_repository_state": _reset_repository_state,
        "base": types.SimpleNamespace(BaseCommand=_BaseCommand),
        "base_adapter": events.base_adapter,
        "exc": types.SimpleNamespace(GitCommandError=_GitCommandError),
        "git_link": events.git_link,
        "git_registry": events.git_registry,
        "github3_exceptions": types.SimpleNamespace(
            ConnectionError=_ConnectionError, UnprocessableEntity=_UnprocessableEntity
        ),
        "rez_git": events.rez_git,
        "textwrap": textwrap,
        "wurlitzer": types.SimpleNamespace(pipes=events.pipes),
    }
