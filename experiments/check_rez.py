"""Exercise inspected Rez snippets with fake external services and no real files."""

import ast
import itertools
import pathlib
import posixpath
import runpy
import sys
from types import SimpleNamespace as Object
from typing import Protocol, cast
from unittest.mock import Mock

from inline import ROOT


class _Function(Protocol):
    def __call__(self, *args: object) -> object: ...


def _inputs(
    case: str, flags: tuple[bool, ...], events: Mock
) -> tuple[str, tuple[object, ...], dict[str, object]]:
    """Create a separate set of dependencies and logs for each invocation."""
    first, second, third = flags

    if case == "levels":
        namespace = Object(
            request="x",
            packages_path="p",
            build_requires=second,
            private_build_requires=third,
        )
        events.resolve.return_value = Object(success=first)
        events.getter.side_effect = str
        events.tree.return_value = "tree"
        events.lines.return_value = ("foo", "bar")

        return (
            "_print_levels",
            (namespace,),
            {
                "resolved_context": Object(ResolvedContext=events.resolve),
                "exception": Object(InvalidContext=ValueError),
                "tree_accumulator": Object(
                    get_attribute_getter=events.getter, collect_tree=events.tree
                ),
                "streamer": Object(printer=events.printer),
                "display_levels": Object(get_lines=events.lines),
            },
        )

    if case == "links":
        requirement = Object(name="x", range_="1")
        package = Object(
            filepath="root/pkg",
            requires=(requirement, Object(name="missing", range_="2")),
        )
        events.lookup.side_effect = lambda name, range_: (
            _Package() if name == "x" else None
        )
        events.primary.return_value = "main" if second else None
        events.fallback.return_value = "api" if third else None
        events.existing.return_value = {"x": ("old", None), "y": ("other", None)}

        return (
            "get_missing_intersphinx_mappings",
            (package, first),
            {
                "os": Object(path=posixpath),
                "exceptions": Object(SphinxFileMissing=ValueError),
                "_is_conf_file_missing": lambda _: True,
                "packages_": Object(get_latest_package=events.lookup),
                "_LOGGER": Object(warning=events.warning),
                "url_help": Object(
                    find_package_documentation=events.primary,
                    find_api_documentation=events.fallback,
                ),
                "get_existing_intersphinx_links": events.existing,
            },
        )

    path = Object(
        join=posixpath.join,
        basename=posixpath.basename,
        dirname=posixpath.dirname,
        relpath=posixpath.relpath,
        exists=lambda _: third,
        isdir=lambda _: second,
    )

    if case == "archive":
        path.isdir = lambda name: name.endswith("dir")
        path.isfile = lambda name: first if name.endswith(".gz") else second
        env = {
            "REZ_BUILD_PROJECT_NAME": "x",
            "PIP_BOY_TAR_LOCATION": "root",
            "REZ_BUILD_VARIANT_SUBPATH": "sub",
        }
        events.extract.return_value = ("a/dir", "a/file")

        if third:
            events.extract.side_effect = RuntimeError("failed")

        return (
            "main",
            ("build", "install"),
            {
                "os": Object(path=path, environ=env),
                "shutil": events.files,
                "_extract_all": events.extract,
                "_delete_children": events.clear,
                "_get_expected_tar_version": lambda: "1",
                "convert_variant_sub_path": str,
            },
        )

    if case != "symlinks":
        raise ValueError(case)

    events.paths.return_value = ("root/a", "root/b") if first else ()
    events.package.return_value = "pkg"
    events.root.return_value = "root"

    return (
        "bake_from_current_environment",
        ("dest", third),
        {
            "os": Object(
                path=path,
                environ={},
                makedirs=events.makedirs,
                remove=events.remove,
                symlink=events.symlink,
            ),
            "pather": Object(get_paths_from_environment=events.paths),
            "finder": Object(get_nearest_rez_package=events.package),
            "inspection": Object(get_packages_path_from_package=events.root),
        },
    )


class _Package:
    """Stand in for a hashable Rez package in trace comparisons."""

    name = "x"

    def __repr__(self) -> str:
        return "Package(x)"


def observe(
    path: pathlib.Path, case: str, flags: tuple[bool, ...]
) -> tuple[object, ...]:
    """Compare result, exception details and ordered external calls."""
    events = Mock()
    name, args, environment = _inputs(case, flags, events)
    tree = ast.parse(path.read_text(encoding="utf8"))

    if any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(tree)):
        raise ValueError(f"Unexpected import in {path}")

    function = cast(
        "_Function", runpy.run_path(str(path), init_globals=environment)[name]
    )

    try:
        result = function(*args)
    except (OSError, ValueError, RuntimeError) as error:
        result = type(error), error.args

    return result, repr(events.mock_calls)


def _find_reviews(run: pathlib.Path) -> list[pathlib.Path]:
    """List the reviewed rewrites and require at least two."""
    reviews = sorted((run / "review").glob("*.py"))

    if len(reviews) < 2:
        raise ValueError("Missing rewrites")

    return reviews


def check(case: str, run: pathlib.Path | None = None) -> None:
    """Verify the inliner and optionally a directory of reviewed candidates."""
    directory = ROOT / case
    paths = [directory / "source.py"]

    if run is not None:
        if (run / "source.py").read_text() != paths[0].read_text():
            raise ValueError("Source changed since generation")

        reviews = _find_reviews(run)

        paths.extend(reviews)

    for flags in itertools.product((False, True), repeat=3):
        expected = observe(directory / "reference.py", case, flags)

        for path in paths:
            actual = observe(path, case, flags)

            if actual != expected:
                raise AssertionError((path, flags, expected, actual))


if __name__ == "__main__":
    check(sys.argv[1], pathlib.Path(sys.argv[2]))
    print("All eight scenarios match the reference.")
