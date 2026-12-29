"""Check reviewed rewrites of the Rez holdout against the frozen source.

The caller must review the module before passing it to check(). Service fakes
isolate the examples from installed Rez packages and the local filesystem.
"""

import ast
import dataclasses
import functools
import pathlib
import posixpath
import types
from types import SimpleNamespace
from typing import Protocol, cast
from unittest.mock import Mock

_ROOT = pathlib.Path(__file__).resolve().parent
_PATH_SEPARATOR = posixpath.sep


# Positional arguments, module bindings and the state that a call may change.
_Prepared = tuple[tuple[object, ...], dict[str, object], object]


class _Function(Protocol):
    def __call__(self, *args: object) -> object: ...


class _Prepare(Protocol):
    def __call__(self, events: Mock, *scenario: object) -> _Prepared: ...


@dataclasses.dataclass(frozen=True)
class _Case:
    """Each scenario produces fresh arguments, bindings and observable state."""

    entry: str
    prepare: object
    scenarios: tuple[tuple[object, ...], ...]


@dataclasses.dataclass(frozen=True)
class _Configuration:
    paths: set[str]
    namespaces: tuple[tuple[str, str], ...]
    partial_matches: bool
    types: str
    aliases: bool
    continue_on_syntax_error: bool


@dataclasses.dataclass(eq=False)
class _Name:
    """Two equal spellings can refer to different syntax nodes."""

    value: str
    parent: SimpleNamespace = dataclasses.field(repr=False)


class _NoGitRepository(Exception):
    """The caller can distinguish a missing repository from a network failure."""


@functools.cache
def _case_table() -> "types.MappingProxyType[str, _Case]":
    """Index the behavior checks by case name."""
    return types.MappingProxyType(
        {
            "move-options": _Case(
                "parse_arguments",
                _move,
                (
                    ((), "", False),
                    (("a",), "from", True),
                    (("a", "b", "a"), "from", False),
                    (("a",), "unknown", False),
                    (("a",), "from,unknown", True),
                    (("a", "missing", "b"), "from", True),
                ),
            ),
            "replacement-span": _Case(
                "get_replacement_indices",
                _replacement,
                (
                    ((), (), False),
                    (("a",), (), False),
                    (("a",), ("b",), False),
                    (("a", "b"), ("a",), False),
                    (("a", "b", "c"), ("a", "d", "c"), False),
                    (("a", "b"), ("a", "b"), True),
                    (("a", "a"), ("a", "a"), False),
                    (("a",), ("a", "b"), False),
                ),
            ),
            "expand-paths": _Case(
                "expand_paths",
                _expand,
                (
                    ("file",),
                    ("file", "/bad"),
                    ("missing", "/src"),
                    ("x/../test.py", "/src"),
                    ("/src",),
                    ("/src/empty",),
                    ("/src/readme", "/bad"),
                    ("/absent",),
                ),
            ),
            "has-documentation": _Case(
                "has_documentation",
                _docs,
                (
                    (False, True, "", "", False),
                    (False, False, "", "", True),
                    (True, True, "", "", False),
                    (True, True, "repo", "", False),
                    (False, False, "repo", "remote", True),
                    (True, False, "repo", "remote", False),
                    (False, False, "repo", "offline", True),
                ),
            ),
            "nearest-node": _Case(
                "_find_nearest_node_index",
                _node,
                (
                    ((), "name"),
                    ((), "unknown"),
                    ((), "tests"),
                    (("unrelated",), "requires"),
                    (("name", "version", "name"), "tests"),
                    (("name", "name"), "version"),
                    (("def requires", "name"), "tests"),
                    (("version", "requires"), "tests"),
                ),
            ),
            "path-parts": _Case(
                "split_path_asunder",
                _parts,
                (
                    ("",),
                    (_PATH_SEPARATOR,),
                    ("file",),
                    ("a/b",),
                    ("a/b/", False),
                    ("a/../b", False),
                    ("a/../b", True),
                    ("/a//b/./c",),
                    ("//host/foo",),
                ),
            ),
            "repository-guess": _Case(
                "_guess_repository_from_symlinks",
                _repository,
                (
                    ("", "", ""),
                    ("one", "", ""),
                    ("", "one", ""),
                    ("one", "one", ""),
                    ("one", "two", ""),
                    ("one", "", "package"),
                    ("one", "", "readlink"),
                    ("", "one", "repo"),
                ),
            ),
        }
    )


def _move(
    events: Mock, paths: tuple[str, ...], types_text: str, partial: bool
) -> "_Prepared":
    """Distinguish raw options from expanded values used only during validation."""
    options = SimpleNamespace(
        paths=paths,
        namespaces="old,new",
        partial_matches=partial,
        types=types_text,
        aliases=not partial,
        continue_on_syntax_error=partial,
    )
    events.parse.return_value = options
    events.cwd.return_value = "/work"

    def expand(path: str, fallback: str) -> set[str]:
        if path == "missing":
            raise ValueError("missing path")

        return {posixpath.join(fallback, path), "/work/shared.py"}

    events.expand.side_effect = expand
    events.namespaces.return_value = (("old", "new"),)
    events.types.return_value = set(types_text.split(",")) if types_text else set()
    events.allowed.return_value = {"from"}

    return (
        (list(paths),),
        {
            "_parse_arguments": events.parse,
            "os": SimpleNamespace(getcwd=events.cwd),
            "finder": SimpleNamespace(expand_paths=events.expand),
            "_expand_namespaces": events.namespaces,
            "_expand_types": events.types,
            "import_registry": SimpleNamespace(get_plugin_types=events.allowed),
            "Configuration": _Configuration,
        },
        options,
    )


def _replacement(
    _events: Mock, words: tuple[str, ...], parts: tuple[str, ...], reverse: bool
) -> "_Prepared":
    """Keep punctuation around the matched names and track edits to their parent."""
    parent = SimpleNamespace(children=["import"])
    names = [_Name(word, parent) for word in words]

    for node in reversed(names) if reverse else names:
        parent.children.extend((node, "."))

    return (names, list(parts)), {}, parent


def _expand(events: Mock, *args: str) -> "_Prepared":
    """Use a fixed file tree with a non-Python file and nested and empty folders."""
    entries = ("/src", "/src/readme", "/src/empty", "/src/test.py")
    events.isdir.side_effect = lambda path: path == "/src"
    events.exists.side_effect = lambda path: path in entries
    events.isfile.side_effect = lambda path: path in ("/src/readme", "/src/test.py")
    events.walk.side_effect = lambda path: (
        (
            ("/src", ("sub",), ("test.py", "readme", "upper.PY")),
            ("/src/sub", (), ("module.py",)),
        )
        if path == "/src"
        else ()
    )
    path = SimpleNamespace(
        isabs=posixpath.isabs,
        normpath=posixpath.normpath,
        join=posixpath.join,
        isdir=events.isdir,
        exists=events.exists,
        isfile=events.isfile,
    )

    return args, {"os": SimpleNamespace(path=path, walk=events.walk)}, None


def _docs(
    events: Mock, built: bool, local: bool, repository: str, remote: str, keep: bool
) -> "_Prepared":
    """Record local short circuits, remote failures and temporary-file policy."""
    events.built.return_value = built
    events.root.return_value = "/pkg"
    events.local.return_value = "conf.py" if local else ""
    events.repository.return_value = repository
    events.keep.return_value = keep
    events.temporary.return_value = "/tmp/package"

    if remote == "offline":
        events.remote.side_effect = ConnectionError("offline")
    else:
        events.remote.return_value = remote

    return (
        (SimpleNamespace(name="pkg"),),
        {
            "inspection": SimpleNamespace(is_built_package=events.built),
            "finder": SimpleNamespace(get_package_root=events.root),
            "conf_manager": SimpleNamespace(get_conf_file=events.local),
            "rez_git": SimpleNamespace(get_repository_url=events.repository),
            "exceptions": SimpleNamespace(NoGitRepository=_NoGitRepository),
            "_is_keep_temporary_files_enabled": events.keep,
            "_get_temporary_directory": events.temporary,
            "git_link": SimpleNamespace(has_package_conf=events.remote),
        },
        None,
    )


def _node(events: Mock, nodes: tuple[str, ...], attribute: str) -> "_Prepared":
    """Check both the nearest preceding attribute and the last matching node."""
    events.assign.side_effect = lambda key, node, inclusive: inclusive and key == node
    events.define.side_effect = lambda key, nodes: f"def {key}" in nodes

    return (
        (list(nodes), attribute),
        {
            "_ATTRIBUTES": ("name", "version", "requires", "tests"),
            "parso_utility": SimpleNamespace(
                find_assignment_nodes=events.assign,
                find_definition_nodes=events.define,
            ),
        },
        None,
    )


def _parts(_events: Mock, *args: object) -> "_Prepared":
    """Keep path semantics independent of the platform running the tests."""
    return args, {"os": SimpleNamespace(path=posixpath)}, None


def _repository(events: Mock, folder: str, file: str, failure: str) -> "_Prepared":
    """Exercise both file and directory symlinks without touching a checkout."""
    links = {
        path: name
        for path, name in (("/pkg/sub", folder), ("/pkg/sub/api.py", file))
        if name
    }
    events.walk.return_value = (
        ("/pkg", ["sub"], ["README"]),
        ("/pkg/sub", [], ["api.py"]),
    )
    events.islink.side_effect = lambda path: path in links
    events.package.side_effect = lambda path: SimpleNamespace(name=links[path])
    events.readlink.return_value = "repo/pkg"
    events.realpath.return_value = "/resolved/repo/pkg"
    events.repo.return_value = "repository"

    if failure:
        getattr(events, failure).side_effect = RuntimeError(failure)

    path = SimpleNamespace(
        join=posixpath.join, islink=events.islink, realpath=events.realpath
    )

    return (
        ("/pkg",),
        {
            "os": SimpleNamespace(
                walk=events.walk, path=path, readlink=events.readlink
            ),
            "finder": SimpleNamespace(get_nearest_rez_package=events.package),
            "_LOGGER": SimpleNamespace(debug=events.debug),
            "git": SimpleNamespace(Repo=events.repo),
        },
        None,
    )




def _observe(
    case: _Case, scenario: tuple[object, ...], module: types.CodeType
) -> tuple[object, ...]:
    """Compare results, failure details, ordered calls and visible input state."""
    events = Mock()
    args, bindings, state = cast(_Prepare, case.prepare)(events, *scenario)
    bindings["__name__"] = "reviewed_rez_fixture"
    exec(module, bindings)  # noqa: S102 - Caller reviews the module before evaluation.
    function = cast("_Function", bindings[case.entry])

    try:
        result = function(*args)
    except Exception as error:  # noqa: BLE001 - Compare precise failure types and arguments.
        outcome: tuple[object, ...] = ("raised", type(error), error.args)
    else:
        outcome = ("returned", type(result), result)

    return outcome, tuple(events.mock_calls), repr((args, state))


def _check(slug: str, source: str) -> int:
    """Execute an inspected module and raise on the first mismatch with its original."""
    case = _case_table()[slug]
    reference = _ROOT / slug / "source.py"
    original = compile(reference.read_bytes(), str(reference), "exec")
    tree = ast.parse(source)

    if any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(tree)):
        raise ValueError(f"{slug}: unexpected import in candidate")

    candidate = compile(tree, f"<{slug}>", "exec")

    for scenario in case.scenarios:
        expected = _observe(case, scenario, original)
        actual = _observe(case, scenario, candidate)

        if expected != actual:
            raise AssertionError(
                f"{slug} {scenario!r}: expected {expected!r}, got {actual!r}"
            )

    return len(case.scenarios)
