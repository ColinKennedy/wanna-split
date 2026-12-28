"""Find the first version after a timestamp, with and without a rank."""

import typing
from unittest import mock


class Version(tuple):
    """A version whose tokens are numbers."""

    __slots__ = ()

    def trim(self, length):
        """Keep the first ``length`` tokens."""
        return Version(self[:length])


class _Package(typing.NamedTuple):
    """A release. The timestamp is zero if nobody recorded one."""

    version: Version
    timestamp: int


class _Scenario(typing.NamedTuple):
    """Packages around the timestamp 100. Without any, the family is unknown."""

    packages: tuple[_Package, ...] | None
    rank: int = 0
    cached: tuple[tuple[str, Version | None], ...] = ()


def _release(*tokens, at):
    return _Package(Version(tokens), at)


_RELEASES = (
    _release(2, 0, 0, at=70),
    _release(2, 0, 5, at=90),
    _release(2, 0, 6, at=110),
    _release(2, 1, 0, at=120),
    _release(2, 1, 1, at=0),
    _release(2, 2, 0, at=140),
)

SCENARIOS = (
    _Scenario(_RELEASES),
    _Scenario(_RELEASES, rank=1),
    _Scenario(_RELEASES, rank=2),
    _Scenario(_RELEASES, rank=3),
    _Scenario(_RELEASES[:2]),
    _Scenario(_RELEASES[:2], rank=3),
    _Scenario(_RELEASES[2:], rank=3),
    _Scenario(_RELEASES[4:5]),
    _Scenario(()),
    _Scenario(None),
    _Scenario(_RELEASES, cached=(("foo", Version((9, 0))),)),
    _Scenario(_RELEASES, cached=(("foo", None), ("bar", Version((1,))))),
)


def prepare(events, scenario):
    """Record what the cache is asked for and what it is given."""
    cache = dict(scenario.cached)
    events.attach_mock(mock.MagicMock(), "cache")
    events.cache.__getitem__.side_effect = cache.__getitem__
    events.cache.__setitem__.side_effect = cache.__setitem__
    if scenario.packages is None:
        events.iter_packages.side_effect = LookupError("unknown family")
    else:
        events.iter_packages.return_value = iter(scenario.packages)
    return ("foo",), {
        "PackageOrder": object,
        "Version": Version,
        "iter_packages": events.iter_packages,
        "self": {
            "_cached_first_after": events.cache,
            "rank": scenario.rank,
            "timestamp": 100,
        },
    }
