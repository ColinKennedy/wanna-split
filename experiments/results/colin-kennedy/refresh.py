"""Refresh current wanna-split plans from the gallery's frozen source snippets."""

import argparse
import hashlib
import itertools
import json
import pathlib
import subprocess
import sys
import tempfile
from typing import NotRequired, TypedDict

# test_gallery_refresh loads this script with runpy.
__all__ = ("main",)

_GALLERY = pathlib.Path(__file__).with_name("index.html")
_RELEASE = _GALLERY.resolve().parents[3] / "target" / "release"
_BINARY = _RELEASE / (
    "wanna-split.exe" if sys.platform == "win32" else "wanna-split"
)
_BATCH_SIZE = 32
_END = "</script>"
_PANELS = (
    ("records", "current"),
    ("fresh", "fresh-current"),
    ("changes", "changes-current"),
    ("second", "second-current"),
    ("third", "third-current"),
    ("rematch", "rematch-current"),
)


class _Source(TypedDict):
    lines: list[str]
    before: NotRequired[str]
    after: NotRequired[str]


class _Item(TypedDict):
    id: str
    name: str
    sha: str
    lo: int
    hi: int
    source: _Source


class _Finding(TypedDict):
    function: str
    plans: list[list[object]]


class _Report(TypedDict):
    file: str
    findings: list[_Finding]


def _script(html: str, name: str) -> tuple[int, int]:
    """Find the payload only, keeping the surrounding HTML byte-for-byte."""
    tag = f'<script id="{name}" type="application/json">'

    if html.count(tag) != 1:
        raise ValueError(f"Expected one gallery marker {tag}")

    start = html.index(tag) + len(tag)
    end = html.find(_END, start)

    if end == -1 or "<script" in html[start:end]:
        raise ValueError(f"Missing closing script tag for {name}")

    return start, end


def _module(item: "_Item") -> str:
    """Recreate the dotted path and line offsets without running the snippet.

    wanna-split names classes and enclosing functions alike and analyzes each body
    independently. Empty class shells give either kind of parent a name.
    """
    source = item["source"]
    lines = source["lines"]

    if "before" in source:
        # The rematch includes both complete modules. Preserve siblings
        # and module-level bindings when checking the selected caller.
        module = source["before"] + "\n".join(lines) + "\n" + source["after"]

        if hashlib.sha256(module.encode()).hexdigest() != item["sha"]:
            raise ValueError(f"Source changed for {item['id']}")

        return module

    *owners, _ = item["name"].split(".")
    shells = tuple(
        "    " * depth + f"class {name}:" for depth, name in enumerate(owners)
    )

    # A module-level conditional indents the definition without adding a name.
    if not owners and lines and lines[0][:1].isspace():
        shells = ("if True:",)

    padding = item["lo"] - len(shells) - 1

    if padding < 0 or not lines or len(lines) != item["hi"] - item["lo"] + 1:
        raise ValueError(f"Inconsistent line numbers for {item['name']}")

    return "\n" * padding + "\n".join((*shells, *lines)) + "\n"


def _analyze(
    items: dict[str, "_Item"], binary: pathlib.Path
) -> dict[str, list[list[object]]]:
    """Match each original by file and qualified name, ignoring child findings."""
    plans: dict[str, list[list[object]]] = {}

    with tempfile.TemporaryDirectory() as folder:
        for batch in itertools.batched(items, _BATCH_SIZE):
            names = tuple(f"{i}.py" for i in range(len(batch)))

            for uid, name in zip(batch, names, strict=True):
                path = pathlib.Path(folder) / name
                path.write_text(_module(items[uid]), encoding="utf-8")

            command: tuple[str | pathlib.Path, ...]
            command = (binary.resolve(), "--json", "--maximum-plans", "3", *names)

            try:
                output = subprocess.check_output(command, cwd=folder)
            except subprocess.CalledProcessError as error:
                if error.returncode != 1:
                    raise

                # The CLI signals findings to CI while still writing the report.
                output = error.output

            reports: list[_Report] = json.loads(output)

            for uid, name, report in zip(batch, names, reports, strict=True):
                if report["file"] != name:
                    raise ValueError(
                        f"Expected a report for {name}, got {report['file']}"
                    )

                plans[uid] = next(
                    (
                        finding["plans"]
                        for finding in report["findings"]
                        if finding["function"] == items[uid]["name"]
                    ),
                    [],
                )

    return plans


def _refresh(html: str, binary: pathlib.Path) -> str:
    """Update all present panels in memory, leaving every frozen result intact."""
    for records, live in _PANELS:
        if records != "records" and not any(
            f'<script id="{name}"' in html for name in (records, live)
        ):
            continue

        start, end = _script(html, live)
        first, last = _script(html, records)
        items = json.loads(html[first:last])["items"]
        plans = _analyze(items, binary)
        payload = json.dumps(plans, separators=(",", ":"), sort_keys=True)
        payload = payload.replace("<", r"\u003c")
        html = html[:start] + payload + html[end:]
        flagged = sum(map(bool, plans.values()))
        print(f"{records} has recommendations for {flagged} of {len(items)} functions.")

    return html


def main(args: list[str] | None = None, gallery: pathlib.Path = _GALLERY) -> int:
    """Write only changed plans, or return 1 for stale data in check mode."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--binary",
        type=pathlib.Path,
        default=_BINARY,
        help="wanna-split executable (default: local release build)",
    )
    parser.add_argument("--check", action="store_true", help="Check without writing")
    options = parser.parse_args(args)

    try:
        html = gallery.read_bytes().decode("utf-8")
        updated = _refresh(html, options.binary)

        if updated != html:
            if options.check:
                print(f"Stale wanna-split plans in {gallery}", file=sys.stderr)

                return 1

            gallery.write_bytes(updated.encode("utf-8"))
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))

    return 0


if __name__ == "__main__":
    sys.exit(main())
