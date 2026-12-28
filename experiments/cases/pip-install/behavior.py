"""Install with old and new Rez, into folders that exist, are missing or are refused.

The parser and the installer are fakes. No folder, archive or process is real.
"""

import functools
import types
import typing
from unittest import mock

_NOT_SET = "<not set>"


class _BadTarLocation(Exception):
    """Stands in for the error about an archive folder that does not exist."""


class _MissingDestination(Exception):
    """Stands in for the error about an install folder that does not exist."""


class _MissingTarLocation(Exception):
    """Stands in for the error about an archive folder that nobody chose."""


class _Scenario(typing.NamedTuple):
    """The options, the environment and what Rez answers."""

    tar_directory: str = "/archives"
    environment: tuple[tuple[str, str], ...] = ()
    install_directory: str = "/packages"
    no_make_folders: bool = False
    keep_temporary_files: bool = False
    hashed_variants: bool = False
    no_dependencies: bool = False
    verbose: bool = False
    is_older_rez: bool = False
    # One entry for each variant that pip gives, true if it is already installed.
    variants: tuple[bool, ...] = (False,)
    fails: bool = False


_ENVIRONMENT = (("PIP_BOY_TAR_LOCATION", "/fallback"),)
SCENARIOS = (
    _Scenario(_NOT_SET),
    _Scenario(_NOT_SET, (("PIP_BOY_TAR_LOCATION", "/missing"),)),
    _Scenario(_NOT_SET, _ENVIRONMENT),
    _Scenario("/missing", _ENVIRONMENT),
    _Scenario(install_directory="/new", no_make_folders=True),
    _Scenario(install_directory="/new", hashed_variants=True, verbose=True),
    _Scenario(keep_temporary_files=True, is_older_rez=True, variants=()),
    _Scenario(no_dependencies=True, variants=(True, False, False)),
    _Scenario(fails=True),
    _Scenario(is_older_rez=True, hashed_variants=True, fails=True),
)


def _make_variant(events, index, is_installed):
    """Answer the dry run with the existing package, if there is one."""
    variant = getattr(events, f"variant_{index}")
    variant.install.side_effect = lambda path, dry_run=False, overrides=None: (
        f"package {index} in {path}" if is_installed or not dry_run else None
    )
    return variant


def prepare(events, scenario):
    """Know three folders and record everything else that touches the disk."""
    arguments = types.SimpleNamespace(
        hashed_variants=scenario.hashed_variants,
        install_directory=scenario.install_directory,
        keep_temporary_files=scenario.keep_temporary_files,
        no_dependencies=scenario.no_dependencies,
        no_make_folders=scenario.no_make_folders,
        python_version="3.9",
        request="six==1.14.0",
        tar_directory=scenario.tar_directory,
        verbose=scenario.verbose,
    )
    parser = events.argparse.ArgumentParser.return_value
    parser.parse_args.return_value = types.SimpleNamespace(
        PACKAGE="six==1.14.0", extra=("--quiet",), pip_ver=None, py_ver="3.9", release=1
    )
    events.get_verbosity_context = mock.MagicMock()
    events.hashed_variant = mock.MagicMock()
    events.patch_local_packages_path = mock.MagicMock()
    events.isdir.side_effect = ("/archives", "/fallback", "/packages").__contains__
    events.expandvars.side_effect = str
    events.expanduser.side_effect = str
    events.mkdtemp.return_value = "/TEMPORARY/build"
    events.pather.normalize.side_effect = str.lower
    events.is_older_rez.return_value = scenario.is_older_rez
    events.pip.pip_install_package.return_value = (
        [
            _make_variant(events, index, is_installed)
            for index, is_installed in enumerate(scenario.variants)
        ],
        [],
    )
    if scenario.fails:
        events.pip.pip_install_package.side_effect = RuntimeError("no such package")
    path = types.SimpleNamespace(
        expanduser=events.expanduser, expandvars=events.expandvars, isdir=events.isdir
    )
    return (arguments,), {
        "_LOGGER": events.logger,
        "_NOT_SET": _NOT_SET,
        "_get_verbosity_context": events.get_verbosity_context,
        "_is_older_rez": events.is_older_rez,
        "argparse": events.argparse,
        "atexit": events.atexit,
        "builder": events.builder,
        "cli_pip": events.cli_pip,
        "exceptions": types.SimpleNamespace(
            BadTarLocation=_BadTarLocation,
            MissingDestination=_MissingDestination,
            MissingTarLocation=_MissingTarLocation,
        ),
        "filer": events.filer,
        "functools": functools,
        "hashed_variant": events.hashed_variant,
        "os": types.SimpleNamespace(
            environ=dict(scenario.environment), makedirs=events.makedirs, path=path
        ),
        "pather": events.pather,
        "pip": events.pip,
        "rez_configuration": types.SimpleNamespace(
            patch_local_packages_path=events.patch_local_packages_path
        ),
        "shutil": events.shutil,
        "tempfile": types.SimpleNamespace(mkdtemp=events.mkdtemp),
    }
