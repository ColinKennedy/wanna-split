"""Publish domain layers into state folders that are missing, stale or special."""

import posixpath
import types

_ROOT = "/alab"
_LAMP = "/alab/entity/lamp01"
_CAMERA = "/alab/entity/camera01"

# Each scenario maps every folder below ``_ROOT`` to the names inside of it.
SCENARIOS = (
    {},
    {_LAMP: ("lamp01.usda", "live", "output"), f"{_LAMP}/live": ()},
    {
        _LAMP: ("live", "modelling", "surfacing", "notes.txt"),
        f"{_LAMP}/live": (),
        f"{_LAMP}/modelling": ("lamp01_modelling.usda", "notes.txt"),
        f"{_LAMP}/surfacing": ("live", "lamp01_surfacing.usdc"),
        f"{_LAMP}/surfacing/live": ("old.usda",),
    },
    {
        _LAMP: ("modelling",),
        f"{_LAMP}/modelling": ("lamp01_modelling.usda",),
        _CAMERA: ("cameracache",),
        f"{_CAMERA}/cameracache": ("camera01_cache.usd", "output"),
        f"{_CAMERA}/cameracache/output": ("shot.abc",),
    },
    {_LAMP: ("modelling",), f"{_LAMP}/modelling": ("notes.txt",)},
    {_LAMP: ("modelling",), f"{_LAMP}/modelling": ("one.usda", "two.usd")},
)


def _get_stateful_name(name, state):
    base, extension = posixpath.splitext(name)
    return f"{base}_{state}{extension}"


def prepare(events, scenario):
    """Serve the scenario's folders and record each change to the disk."""
    events.glob.return_value = tuple(
        path for path in (_LAMP, _CAMERA) if path in scenario
    )
    events.listdir.side_effect = scenario.__getitem__
    events.isdir.side_effect = scenario.__contains__
    return (_ROOT,), {
        "_ENTITY_DIRECTORY_TEMPLATE": "entity/*",
        "_FORMAT_EXTENSIONS": (".usd", ".usda", ".usdc"),
        "_STATE_NAMES": frozenset(("delivered", "live", "output")),
        "_get_stateful_name": _get_stateful_name,
        "glob": types.SimpleNamespace(glob=events.glob),
        "os": types.SimpleNamespace(
            listdir=events.listdir,
            makedirs=events.makedirs,
            path=types.SimpleNamespace(
                basename=posixpath.basename,
                dirname=posixpath.dirname,
                isdir=events.isdir,
                join=posixpath.join,
            ),
            remove=events.remove,
        ),
        "shutil": types.SimpleNamespace(copy2=events.copy2, rmtree=events.rmtree),
    }
