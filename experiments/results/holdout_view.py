"""Build an offline holdout comparison from reviewed JSON. Never run the snippets."""

import argparse
import ast
import hashlib
import io
import json
import keyword
import re
import tokenize
from pathlib import Path
from typing import NotRequired, TypedDict, cast

_HERE = Path(__file__).parent
_ARMS = ("guided", "unaided")
_CHOICE = (*_ARMS, "tie")
_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


class _Record(TypedDict):
    slug: str
    function: str
    status: str
    source: str
    guidance: NotRequired[str]
    checks: int
    votes: list[dict[str, object]]


class _Data(TypedDict):
    cases: list[_Record]


def _highlight(lines: list[str], source: str) -> list[list[tuple[int, int, str]]]:
    """Map Python tokens to UTF-16 offsets so JS can slice the unmodified lines."""
    spans: list[list[tuple[int, int, str]]] = [[] for line in lines]
    previous = ""

    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        kind = {
            tokenize.NUMBER: "number",
            tokenize.STRING: "string",
            tokenize.COMMENT: "comment",
        }.get(token.type)

        if token.type == tokenize.NAME:
            if keyword.iskeyword(token.string):
                kind = "keyword"
            elif previous in ("def", "class"):
                kind = "definition"

        previous = token.string

        if kind:
            start, left = token.start
            end, right = token.end

            for number in range(start, end + 1):
                line = lines[number - 1]
                a = left if number == start else 0
                b = right if number == end else len(line)

                if b > a:
                    spans[number - 1].append(
                        (
                            len(line[:a].encode("utf-16-le")) // 2,
                            len(line[:b].encode("utf-16-le")) // 2,
                            kind,
                        )
                    )

    return spans


def _module(source: str, function: str) -> dict[str, object]:
    """Find the entry point and preserve full file coordinates, including decorators."""
    lines = source.replace("\r\n", "\n").rstrip("\n").split("\n")
    tree = ast.parse(source)
    functions = tuple(node for node in ast.walk(tree) if isinstance(node, _FUNCTIONS))
    caller = next(
        (node for node in functions if node.name == function.rsplit(".", 1)[-1]), None
    )

    if caller is None:
        raise ValueError(f"Could not find {function}")

    doc = caller.body[0]
    doc_end = cast("int", doc.end_lineno)
    # Keep the signature and any statement sharing the final line visible.
    fold = (
        ast.get_docstring(caller) is not None
        and doc.lineno > caller.lineno
        and not lines[doc.lineno - 1][: doc.col_offset].strip()
        and not lines[doc_end - 1].encode()[doc.end_col_offset :].strip()
    )

    return {
        "doc": (doc.lineno, doc.end_lineno) if fold else None,
        "lines": lines,
        "spans": _highlight(lines, source),
        "start": min(node.lineno for node in (caller, *caller.decorator_list)),
        "end": caller.end_lineno,
        "helpers": [
            (node.name, node.lineno) for node in functions if node is not caller
        ],
    }


def _require_slug(record: "_Record") -> str:
    """Accept only a slug that is safe to use in the page."""
    slug = record["slug"]

    if not re.fullmatch(r"[a-zA-Z0-9_.-]+", slug):
        raise ValueError(f"Invalid case slug {slug!r}")

    return slug


def _case(record: "_Record") -> dict[str, object]:
    """Keep the source and findings visible even when no valid pair exists."""
    slug = _require_slug(record)

    values = cast("dict[str, object]", record)
    case = {
        key: values[key] for key in ("slug", "origin", "function", "status", "note")
    }
    case["source"] = _module(record["source"], record["function"])
    case["guidance"] = record.get("guidance", "")

    if record["status"] != "scored":
        return case

    for arm in _ARMS:
        case[arm] = _module(cast("str", values[arm]), record["function"])

    # Stable ordering independent of the grade, including across shared links.
    case["first"] = _ARMS[hashlib.sha256(slug.encode()).digest()[0] % 2]
    case["checks"] = record["checks"]
    first, second = record["votes"]

    if {first["guided_first"], second["guided_first"]} != {True, False}:
        raise ValueError(f"Missing reversed order in {slug}")

    for axis, key in (
        ("winner", "outcome"),
        ("caller", "caller_outcome"),
        ("implementation", "implementation_outcome"),
    ):
        a, b = first[axis], second[axis]
        outcome = a if a == b else "disagreement"

        if a not in _CHOICE or b not in _CHOICE or values[key] != outcome:
            raise ValueError(f"Invalid {axis} verdict in {slug}")

        case[key] = outcome

    fields = (
        "guided_first",
        "winner",
        "caller",
        "implementation",
        "reason",
        "risk",
        "caller_reason",
        "implementation_reason",
    )
    case["votes"] = [{key: vote[key] for key in fields} for vote in (first, second)]

    return case


def _read_cases(data: "_Data") -> list[dict[str, object]]:
    """Read the cases and require unique slugs."""
    cases = [_case(item) for item in data["cases"]]

    if not cases or len({item["slug"] for item in cases}) != len(cases):
        raise ValueError("Expected one or more unique cases")

    return cases


def _serialize(
    cases: list[dict[str, object]], settings: dict[str, object]
) -> str:
    """Add the license and escape the JSON for a script element."""
    report = {key: settings[key] for key in ("editor", "judge", "style")}
    report["cases"] = cases
    report["license"] = (_HERE.parent / "holdout" / "stdlib" / "LICENSE.txt").read_text(
        encoding="utf8"
    )
    payload = json.dumps(report, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )

    return payload


def _encode_report(cases: list[dict[str, object]], data: "_Data") -> str:
    """Encode the report so that it can sit inside a script element."""
    settings = cast("dict[str, object]", data)
    payload = _serialize(cases, settings)

    return payload


def _build(data: "_Data") -> str:
    """Embed only display data, escaping every less-than sign in the JSON payload."""
    cases = _read_cases(data)

    payload = _encode_report(cases, data)
    template = (_HERE / "holdout_view.html.template").read_text(encoding="utf8")

    return template.replace("__DATA__", payload)


def _read_report() -> tuple[Path, str]:
    """Read the command line and build the page from its input."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=_HERE / "holdout.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.input.with_suffix(".html")

    if output.resolve() == args.input.resolve():
        parser.error("Output must be different from input")

    report = _build(json.loads(args.input.read_text(encoding="utf-8-sig")))

    return output, report


def _main() -> None:
    """Publish the report next to the input, or at a supplied output path."""
    output, report = _read_report()
    output.write_text(report, encoding="utf8", newline="\n")
    print(f"Wrote {output}")


if __name__ == "__main__":
    _main()
