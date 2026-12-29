"""Read JSON from either side of the CLI exit status change."""

import json
import pathlib
import subprocess
from typing import Required, TypedDict


class OperationReport(TypedDict, total=False):
    """One range of lines in ``--json`` output, with the fields that are read here."""

    start: Required[int]
    end: Required[int]
    inputs: list[str]
    outputs: list[str]
    children: list["OperationReport"]
    code: str
    hidden: list[str]
    appends_to: str
    checks: bool
    converts: str
    fills: str
    owned_closure: object
    resolved_from: str
    returns: str
    reuse: int


class Finding(TypedDict):
    """The alternative plans for one function."""

    function: str
    plans: list[list[OperationReport]]


class FileReport(TypedDict):
    """Everything reported about one file."""

    file: str
    findings: list[Finding]


def lint(
    command: tuple[str | pathlib.Path, ...], *, cwd: pathlib.Path | None = None
) -> list[FileReport]:
    """Accept clean runs and findings, and propagate failures to run the linter.

    Comparisons can include 0.1.1, which returned zero even with findings.
    """
    try:
        output = subprocess.check_output(command, cwd=cwd)
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise

        output = error.output

    reports: list[FileReport] = json.loads(output)

    return reports
