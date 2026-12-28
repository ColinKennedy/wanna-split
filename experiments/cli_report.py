"""Read JSON from either side of the CLI exit status change."""

import json
import pathlib
import subprocess


def lint(
    command: tuple[str | pathlib.Path, ...], *, cwd: pathlib.Path | None = None
) -> list[dict]:
    """Accept clean runs and findings, and propagate failures to run the linter.

    Comparisons can include 0.1.1, which returned zero even with findings.
    """
    try:
        output = subprocess.check_output(command, cwd=cwd)
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise
        output = error.output
    return json.loads(output)
