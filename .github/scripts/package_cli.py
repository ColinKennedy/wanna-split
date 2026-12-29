"""Check the installed wheel and archive that same executable for GitHub."""

import argparse
import importlib.metadata
import pathlib
import platform
import subprocess
import sysconfig
import tarfile
import zipfile

_CLI = "wanna-split"


def _installed_binary(version: str) -> pathlib.Path:
    """Both the Python distribution and the executable must match the tag."""
    installed = importlib.metadata.version(_CLI)

    if installed != version:
        raise SystemExit(f"Expected {_CLI} {version}, installed {installed}")

    executable = f"{_CLI}.exe" if platform.system() == "Windows" else _CLI
    binary = pathlib.Path(sysconfig.get_path("scripts")) / executable
    reported = subprocess.check_output([binary, "--version"], encoding="utf-8").strip()

    if reported != f"{_CLI} {version}":
        raise SystemExit(f"Expected {_CLI} {version}, got {reported!r}")

    return binary


def _platform_name(os_name: str, version: str) -> str:
    """Finish the archive name with the processor."""
    machine = platform.machine().lower()
    cpu = {"amd64": "x86_64", "aarch64": "arm64"}.get(machine, machine)
    name = f"{_CLI}-{version}-{os_name}-{cpu}"

    return name


def _archive_name(system: str, version: str) -> str:
    """Name the archive after the version, system and processor."""
    os_name = "macos" if system == "Darwin" else system.lower()
    name = _platform_name(os_name, version)

    return name


def _archive(binary: pathlib.Path, version: str) -> None:
    """Preserve the executable bit when unpacking on Linux and macOS."""
    system = platform.system()
    name = _archive_name(system, version)
    folder = pathlib.Path("artifacts", "bin")
    folder.mkdir(parents=True, exist_ok=True)

    if system == "Windows":
        with zipfile.ZipFile(
            folder / f"{name}.zip", "w", zipfile.ZIP_DEFLATED
        ) as archive:
            archive.write(binary, arcname=binary.name)
    else:
        with tarfile.open(folder / f"{name}.tar.gz", "w:gz") as bundle:
            bundle.add(binary, arcname=binary.name)


def _main() -> None:
    """Verify the installed executable and archive it."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="The version accepted by the PR check")
    args = parser.parse_args()
    binary = _installed_binary(args.version)
    _archive(binary, args.version)


if __name__ == "__main__":
    _main()
