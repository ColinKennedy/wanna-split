"""Run `privata` on a copy of the tracked files that leaves out test inputs.

Privata has no setting that excludes files. The frozen experiment inputs keep the
public names that their experiments call, so they must not be reported.
"""

import pathlib
import shutil
import subprocess
import sys
import tempfile

_TEST_INPUTS = (
    "documentation/examples/**",
    "experiments/cases/**",
    "experiments/holdout/*/*/source.py",
    "tests/**",
)


def _main() -> None:
    """Copy the tree, then report what privata finds in the copy."""
    listed = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        encoding="utf-8",
    )

    with tempfile.TemporaryDirectory() as folder:
        for name in filter(None, listed.split("\0")):
            source = pathlib.Path(name)
            skipped = any(source.full_match(pattern) for pattern in _TEST_INPUTS)

            if skipped or not source.is_file():
                continue

            target = pathlib.Path(folder, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)

        sys.exit(subprocess.run(["privata", folder], check=False).returncode)


if __name__ == "__main__":
    _main()
