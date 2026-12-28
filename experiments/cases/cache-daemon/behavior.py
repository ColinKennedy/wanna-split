"""Run the package cache until it is idle or full, or until something breaks."""

import dataclasses
import errno
import io
import itertools
import json
import posixpath
import types

_DAY = 3600 * 24
_NOW = 100 * _DAY
_LOGS = "/cache/.sys/log"
_PENDING = "/cache/.sys/pending"


class _PackageCacheError(Exception):
    """The variant can never be cached."""


@dataclasses.dataclass(frozen=True)
class _Scenario:
    """A cache. ``pending`` holds the file names that each step finds, in order.

    ``added`` is what caching a variant leads to: the name of a status or an error.
    ``logs`` maps each old log file to its age in days.
    """

    pending: tuple[tuple[str, ...], ...] = ((),)
    added: str | Exception = "CREATED"
    wait: bool = True
    is_full: bool = False
    fits: bool = True
    read_error: Exception | None = None
    logging_file: str = ""
    logs: tuple[tuple[str, int], ...] = ()
    log_error: Exception | None = None
    clean_limit: int = 0
    clean_error: Exception | None = None


_ONE = (("maya.json",), ())

SCENARIOS = (
    _Scenario(),
    _Scenario(logging_file="logging.conf"),
    _Scenario(logs=(("new.log", 1), ("old.log", 30))),
    _Scenario(logs=(("new.log", 1),), log_error=PermissionError("denied")),
    _Scenario(is_full=True, clean_limit=10),
    _Scenario(_ONE),
    _Scenario(_ONE, "FOUND"),
    _Scenario(_ONE, "COPYING"),
    _Scenario(_ONE, "COPY_STALLED"),
    # The step after this one must not pick the same file again.
    _Scenario((("maya.json",), ("maya.json",)), "COPYING", wait=False),
    _Scenario((("maya.json",), ("nuke.json",), ()), "FOUND", wait=False),
    _Scenario(_ONE, fits=False),
    _Scenario(_ONE, _PackageCacheError("not cachable")),
    _Scenario(_ONE, OSError("disk is full")),
    _Scenario(_ONE, read_error=FileNotFoundError(errno.ENOENT, "gone")),
    _Scenario(_ONE, read_error=PermissionError(errno.EACCES, "denied")),
    _Scenario(clean_limit=10, clean_error=ValueError("cannot clean")),
)


def _get_variant(handle):
    return types.SimpleNamespace(root=f"/packages/{handle['name']}", uri=handle["name"])


def prepare(events, scenario):
    """Serve the queue of pending files and record everything else."""
    ages = dict(scenario.logs)
    pending = iter(scenario.pending)
    statuses = {"FOUND": 1, "CREATED": 2, "COPYING": 3, "COPY_STALLED": 4}

    def _listdir(path):
        return tuple(ages) if path == _LOGS else next(pending)

    def _stat(path):
        if scenario.log_error:
            raise scenario.log_error
        age = ages[posixpath.basename(path)]
        return types.SimpleNamespace(st_ctime=_NOW - age * _DAY)

    def _open(path):
        if scenario.read_error:
            raise scenario.read_error
        return io.StringIO(json.dumps({"name": posixpath.basename(path)}))

    def _add_variant(variant, wait_for_copying, logger):
        if isinstance(scenario.added, Exception):
            raise scenario.added
        return f"/cache/{variant.uri}", statuses[scenario.added]

    events.add_variant.side_effect = _add_variant
    events.cache_near_full.return_value = scenario.is_full
    events.clean.side_effect = scenario.clean_error
    events.getenv.return_value = scenario.logging_file
    events.listdir.side_effect = _listdir
    events.open.side_effect = _open
    events.random.randint.return_value = 0
    events.stat.side_effect = _stat
    events.time.strftime.return_value = "today.log"
    events.time.time.side_effect = itertools.count(_NOW)
    events.variant_meets_space_requirements.return_value = scenario.fits
    return (scenario.wait,), {
        "self": {
            "_log_dir": _LOGS,
            "_pending_dir": _PENDING,
            "add_variant": events.add_variant,
            "cache_near_full": events.cache_near_full,
            "clean": events.clean,
            "variant_meets_space_requirements": events.variant_meets_space_requirements,
            **{f"VARIANT_{name}": value for name, value in statuses.items()},
        },
        "ColorizedStreamHandler": events.ColorizedStreamHandler,
        "PackageCacheError": _PackageCacheError,
        "config": types.SimpleNamespace(
            package_cache_clean_limit=scenario.clean_limit,
            package_cache_log_days=7,
            package_cache_space_buffer=1024**2,
        ),
        "errno": errno,
        "get_variant": _get_variant,
        "json": json,
        "logging": events.logging,
        "open": events.open,
        "os": types.SimpleNamespace(
            getenv=events.getenv,
            listdir=events.listdir,
            path=posixpath,
            stat=events.stat,
        ),
        "random": events.random,
        "safe_remove": events.safe_remove,
        "time": events.time,
    }
