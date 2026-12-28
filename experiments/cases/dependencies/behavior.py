"""Follow the imports of some files to modules, not all of which can be found."""

import posixpath
import types
import typing

_FILES = types.MappingProxyType(
    {
        "/empty": (),
        "/python": ("/python/first.py", "/python/broken.py", "/python/last.py"),
        "/broken": ("/broken/broken.py",),
        "/cursed": ("/cursed/cursed.py",),
    }
)
_IMPORTS = types.MappingProxyType(
    {
        "/python/first.py": ("foo", "foo.bar"),
        "/python/last.py": ("foo", ".relative", "missing", "failing", "sys"),
        "/cursed/cursed.py": ("cursed",),
    }
)


class _Module(typing.NamedTuple):
    """An imported name. Equal names count as the same import."""

    namespace: str

    def get_namespace(self):
        """Give the name that the function searches for."""
        return self.namespace


class _Cursed:
    """A module that fails as soon as anything asks where it is."""

    @property
    def __file__(self):
        """Fail with something other than the expected ``AttributeError``."""
        raise OSError("stale file handle")


SCENARIOS = (
    (),
    ("/empty",),
    ("/python",),
    ("/python", "/broken"),
    ("/python", "/empty", "/python"),
    ("/cursed",),
    ("/python", "/gone", "/lost"),
)


def _get_namespaces_from_file(path, **_):
    """Read the imports of a file, or fail to parse it."""
    if path not in _IMPORTS:
        raise SyntaxError(path)
    return {_Module(name) for name in _IMPORTS[path]}


def _get_nearest_module(namespace):
    """Import a module. ``sys`` is built in and has no file."""
    if namespace == "failing":
        raise ImportError(namespace)
    if namespace == "missing":
        return None
    if namespace == "sys":
        return types.SimpleNamespace(name=namespace)
    if namespace == "cursed":
        return _Cursed()
    return types.SimpleNamespace(__file__=f"/lib/../lib/{namespace}.py")


def prepare(events, scenario):
    """Serve the files and modules above to the directories of the scenario."""
    events.isdir.side_effect = _FILES.__contains__
    events.iter_python_files.side_effect = _FILES.__getitem__
    events.get_namespaces_from_file.side_effect = _get_namespaces_from_file
    events.get_nearest_module.side_effect = _get_nearest_module
    events.realpath.side_effect = posixpath.normpath
    return (scenario,), {
        "_LOGGER": events.logger,
        "_get_nearest_module": events.get_nearest_module,
        "import_parser": types.SimpleNamespace(
            get_namespaces_from_file=events.get_namespaces_from_file
        ),
        "os": types.SimpleNamespace(
            path=types.SimpleNamespace(isdir=events.isdir, realpath=events.realpath)
        ),
        "packaging": types.SimpleNamespace(iter_python_files=events.iter_python_files),
    }
