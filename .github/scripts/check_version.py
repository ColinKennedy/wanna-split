"""Print the CLI version if it is newer than the version on the base branch."""

import argparse
import pathlib
import re
import subprocess
import tomllib

_MANIFEST = pathlib.Path("wanna-split", "Cargo.toml")


def _read_version(manifest: str) -> str:
    """Require a release number that is identical in Cargo, Git tags and PyPI."""
    version = tomllib.loads(manifest).get("package", {}).get("version")

    if not isinstance(version, str) or not re.fullmatch(
        r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version
    ):
        raise ValueError(f"Expected MAJOR.MINOR.PATCH in {_MANIFEST}, got {version!r}")

    return version


def _base_version(base: str) -> str | None:
    """A README-only base has no CLI yet. A missing Git revision is an error."""
    path = _MANIFEST.as_posix()

    if not subprocess.check_output(["git", "ls-tree", "--name-only", base, "--", path]):
        return None

    manifest = subprocess.check_output(["git", "show", f"{base}:{path}"])

    return _read_version(manifest.decode("utf-8"))


def _numbers(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _compare_base(parser: argparse.ArgumentParser) -> tuple[str, str | None]:
    """Read both versions for the base revision on the command line."""
    args = parser.parse_args()

    try:
        previous = _base_version(args.base)
        current = _read_version(_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error

    return current, previous


def _read_versions() -> tuple[str, str | None]:
    """Read the proposed version and the one on the base revision."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Git revision before the pull request")
    current, previous = _compare_base(parser)

    return current, previous


def _main() -> None:
    """Compare the proposed tree to the exact revision that received the change."""
    current, previous = _read_versions()

    if previous is not None and _numbers(current) <= _numbers(previous):
        raise SystemExit(
            f"Bump {_MANIFEST} above {previous} (found {current}). "
            "Run cargo check and commit Cargo.lock too."
        )

    print(current)


if __name__ == "__main__":
    _main()
