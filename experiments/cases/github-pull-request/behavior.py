"""Create pull requests with every source of users, reviewers and assignees.

One path cannot be compared. After a refusal with the code 422, the original
goes on to use a pull request that it never got, and the check does not accept
an ``UnboundLocalError``.
"""

import collections
import re
import types
import typing

_CONVENTIONS = (
    re.compile(
        r"""
        (?:(?P<protocol>http|https)://)?
        (?:www\.)?
        (?P<base>.+)/(?P<owner>[\w\-_]+)/(?P<repository_name>[\w\-_]+)
        (?:\.git)?$
        """,
        re.VERBOSE,
    ),
    re.compile(
        r"""
        (?P<protocol>git)@
        (?P<base>.+):(?P<owner>[\w\-_]+)/(?P<repository_name>[\w\-_]+)
        (?:\.git)?$
        """,
        re.VERBOSE,
    ),
)
_ParsedRepository = collections.namedtuple(
    "_ParsedRepository", "protocol base owner name"
)
_User = collections.namedtuple("_User", "login name email bio")


class UnprocessableEntity(Exception):
    """A pull request which GitHub refused."""

    code = 500
    errors = ("already exists",)


class _PullRequest:
    """Report the assignees along with the reviewers, since both have to match."""

    def __init__(self, events):
        self._events = events
        self.assignees = ()

    def create_review_requests(self, reviewers):
        """Copy the lists, because the caller could still change them."""
        self._events.review(tuple(self.assignees), tuple(reviewers))


class _Scenario(typing.NamedTuple):
    """One request. ``users`` is the path of a cache of users."""

    url: str = "https://github.com/foo/bar.git"
    users: str = ""
    assignee: str = ""
    authors: tuple | None = ("Ann Lee", "somebody", "bob@example.com")
    contributors: tuple = ("carol", "ann", "carol")
    fallback: tuple | None = None
    error: Exception | None = None


_USERS = (
    _User("ann", "Ann Lee", "", ""),
    _User("bob", "Robert", "", "Write to bob@example.com"),
)

SCENARIOS = (
    _Scenario(),
    _Scenario(url="git@github.com:foo/bar.git", users="/users.json"),
    _Scenario(url="not a repository"),
    _Scenario(authors=None, contributors=(), fallback=("dave", "erin")),
    _Scenario(authors=("owner", "ann"), contributors=("owner",)),
    _Scenario(assignee="bob"),
    _Scenario(assignee="nobody", users="/users.json"),
    _Scenario(error=UnprocessableEntity("refused")),
    _Scenario(error=ConnectionError("offline"), assignee="bob"),
)


def prepare(events, scenario):
    """Know one user more in the cache than on the site."""
    events.get_all_users.return_value = _USERS
    events.read_users.return_value = (
        *_USERS,
        _User("some", "somebody", "", ""),
    )
    events.contributors.return_value = tuple(
        types.SimpleNamespace(login=login) for login in scenario.contributors
    )
    events.create_pull.side_effect = (scenario.error or _PullRequest(events),)
    events.repository.return_value = types.SimpleNamespace(
        owner=types.SimpleNamespace(login="owner"),
        contributors=events.contributors,
        create_pull=events.create_pull,
    )
    details = types.SimpleNamespace(
        url=scenario.url, source="feature", destination="master"
    )
    arguments = ("Title", "Body", details, scenario.users, scenario.assignee)
    return arguments, {
        "base_adapter": types.SimpleNamespace(BaseAdapter=object),
        "get_all_users": events.get_all_users,
        "github3_exceptions": types.SimpleNamespace(
            UnprocessableEntity=UnprocessableEntity
        ),
        "_CONVENTIONS": _CONVENTIONS,
        "_LOGGER": events.logger,
        "_ParsedRepository": _ParsedRepository,
        "_read_users_from_cache": events.read_users,
        "self": {
            "_base_url": "https://api.example",
            "_fallback_reviewers": scenario.fallback,
            "_package": types.SimpleNamespace(authors=scenario.authors),
            "_token": "token",
            "_user": types.SimpleNamespace(repository=events.repository),
            "_verify": True,
        },
    }
