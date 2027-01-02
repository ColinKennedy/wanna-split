"""Show what wanna-split does to each example in ``tests``, as Python files.

Each example is in the folder that says what wanna-split thinks of it:

- ``bad/<topic>/``: it suggests a split. ``before.py`` is the original, and ``after.py``
  has the best plan carried out.
- ``good/<topic>.py``: it suggests nothing.

Two comments with ``# split``, or one for a single line, ask another question: can
these lines move at all, even if nobody would suggest it?

- ``movable/<topic>/``: they can, and ``after.py`` moves exactly those.
- ``immovable/<topic>.py``: they cannot, but wanna-split suggests another split. If it
  suggests nothing, the example is a good one.

wanna-split never sees these comments. It gets a copy of each file without them.

Topics that start with ``reordering_`` use ``--allow-reordering``.

``python -B experiments/fixtures.py`` lists the files that are out of date, and
``--update`` writes them again. Read the diff afterwards.
"""

import argparse
import ast
import collections.abc
import concurrent.futures
import itertools
import json
import pathlib
import re
import subprocess
import tempfile
import textwrap
import typing

import cli_report
import extract

_TESTS = pathlib.Path(__file__).resolve().parents[1] / "tests"

_ROOT = _TESTS.parent
_CARGO = ("cargo", "run", "--quiet", "--locked", "-p", "wanna-split")
_CLI = (*_CARGO, "--", "--isolated", "--no-respect-gitignore", "--json")
_RANGES = (*_CARGO, "--example", "ranges", "--")
# Windows limits the length of a command.
_BATCH = 100

_REORDERING = "reordering_"
# These folders have a ``before.py`` and an ``after.py`` for each topic.
_PAIRS = ("bad", "movable")
_SINGLES = ("good", "immovable")

_MARK = re.compile(r"  # split$", re.MULTILINE)
_MARK_TEXT = "# split"
_HELPER = re.compile(r"_lines_\d+_\d+")


class _Movable(typing.TypedDict):
    """One line range that ``examples/ranges.rs`` says can move."""

    function: str
    start: int
    end: int
    inputs: list[str]
    outputs: list[str]


class _Split(typing.NamedTuple):
    """Ranges of one function that move, and a remark for each helper."""

    function: str
    operations: tuple[extract.Operation, ...]
    notes: collections.abc.Mapping[str, str]


class _Fixture(typing.NamedTuple):
    """One example, its folder, and what it looks like after the splits."""

    path: pathlib.Path
    kind: str
    expected: str

    def get_after(self) -> pathlib.Path | None:
        """Find the file that shows the result, if there should be one."""
        is_pair = _get_kind(self.path) in _PAIRS

        return self.path.with_name("after.py") if is_pair else None

    def find_problem(self) -> str | None:
        """Explain what is wrong with the files, if anything."""
        if _get_kind(self.path) != self.kind:
            return f"belongs in {self.kind}"

        after = self.get_after()

        if after and (not after.is_file() or _read(after) != self.expected):
            return "has an after.py that is out of date"

        return None


class _Writer:
    """Carry out splits in the text, so that comments and quotes stay.

    ``extract`` does the same to the syntax tree. Each part of the text has to
    agree with it, or the part is written from the tree instead.
    """

    def __init__(self, source: str, split: _Split) -> None:
        self._lines = tuple(source.split("\n"))
        self._split = split
        self._tree = ast.parse(
            extract.extract(source, split.function, split.operations)
        )
        self._calls = {
            match.group(): node
            for node in ast.walk(self._tree)
            if isinstance(node, (ast.Assign, ast.Expr, ast.Return))
            and (match := _HELPER.search(ast.unparse(node)))
        }

    def _find_moved(
        self, operation: extract.Operation
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        """Get the lines that end up above the call, and those below it."""
        if operation.reorder is None:
            return (), ()

        lines = self._lines[operation.reorder.start - 1 : operation.reorder.end]

        return (lines, ()) if operation.reorder.goes_before else ((), lines)

    def _replace(
        self, start: int, end: int, operations: tuple[extract.Operation, ...]
    ) -> str:
        """Copy some lines, with a call in the place of each operation."""
        parts: list[str] = []

        for operation in operations:
            parts.extend(self._lines[start - 1 : operation.start - 1])
            first = self._lines[operation.start - 1]
            margin = first[: len(first) - len(first.lstrip())]
            before, after = self._find_moved(operation)
            call = self._calls.get(_name_helper(operation))

            parts.extend(before)

            if call is not None:
                parts.append(margin + ast.unparse(call))

            if operation.early:
                test = ast.unparse(operation.early.write_test())
                parts.append(textwrap.indent(test, margin))

            parts.extend(after)

            start = operation.end + 1

        return "\n".join((*parts, *self._lines[start - 1 : end]))

    def write_caller(self, index: int, node: ast.stmt) -> str:
        """Write the statement at the top of the module that has the calls."""
        text = self._replace(_find_start(node), _find_end(node), self._split.operations)

        return _prefer(text, self._tree.body[index])

    def _copy_moved(self, operation: extract.Operation) -> str:
        """Copy the lines of a helper, without one that leaves the range first."""
        body = self._replace(operation.start, operation.end, operation.children)
        leaving = itertools.chain.from_iterable(self._find_moved(operation))
        text = "".join(f"{line}\n" for line in leaving)

        return body.replace(text, "", 1)

    def _write_helper(
        self,
        helper: ast.FunctionDef | ast.AsyncFunctionDef,
        operation: extract.Operation,
    ) -> str:
        """Write the lines that moved, and what they give back."""
        note = self._split.notes.get(helper.name)
        remark = (f"# {note}",) if note else ()
        text = self._write_text(helper, operation)

        return "\n".join((*remark, text))

    def write_helpers(self) -> tuple[str, ...]:
        """Write the new functions that ended up at the top of the module."""
        operations = {
            _name_helper(item): item
            for outer in self._split.operations
            for item in outer.flatten()
        }

        return tuple(
            self._write_helper(node, operations[node.name])
            for node in self._tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name in operations
        )

    def _write_text(
        self,
        helper: ast.FunctionDef | ast.AsyncFunctionDef,
        operation: extract.Operation,
    ) -> str:
        """Write the new function without a remark."""
        body = self._copy_moved(operation)

        if operation.early and operation.early.flag:
            body = _add_flag(body)

        return _write_function(helper, body, gives_back=bool(operation.outputs))



def _read(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8")


def _get_kind(path: pathlib.Path) -> str:
    """Get the folder of ``bad/<topic>/before.py`` or ``good/<topic>.py``."""
    return path.parents[path.name == "before.py"].name


def _choose_kind(source: str, expected: str, plans: tuple[_Split, ...]) -> str:
    """Find the folder that an example belongs in."""
    has_marks = bool(_find_marks(source))

    if expected != source:
        return "movable" if has_marks else "bad"

    return "immovable" if has_marks and plans else "good"


def _is_reordering(path: pathlib.Path) -> bool:
    topic = path.parent.name if path.name == "before.py" else path.stem

    return topic.startswith(_REORDERING)


def _find_end(node: ast.stmt) -> int:
    return node.end_lineno or node.lineno


def _find_start(node: ast.stmt) -> int:
    decorators: list[ast.expr] = getattr(node, "decorator_list", [])

    return min((node.lineno, *(item.lineno for item in decorators)))


def _name_helper(operation: extract.Operation) -> str:
    return f"_lines_{operation.start}_{operation.end}"


# Asking wanna-split


def _describe_move(move: cli_report.ReorderReport) -> str:
    """Say which line of ``before.py`` moves, and how sure wanna-split is."""
    is_up = move["to"] == "before"
    place = (
        f"above line {move['passes']['start']}"
        if is_up
        else (f"below line {move['passes']['end']}")
    )

    return f"Line {move['start']} moves {place}, {move['safety']}: {move['reason']}"


def _list_notes(
    report: cli_report.OperationReport,
) -> collections.abc.Iterator[tuple[str, str]]:
    """Write down what the code of a helper does not show by itself."""
    changed = ", ".join(report.get("mutates", ()))
    note = f"{report['code']}, changes {changed}" if changed else report["code"]
    move = report.get("reorder")

    if move:
        note = f"{note}\n# {_describe_move(move)}"

    yield f"_lines_{report['start']}_{report['end']}", note

    for child in report.get("children", ()):
        yield from _list_notes(child)


def _read_finding(finding: cli_report.Finding) -> _Split:
    plan = finding["plans"][0]

    return _Split(
        finding["function"],
        tuple(map(extract.Operation.parse, plan)),
        dict(itertools.chain.from_iterable(map(_list_notes, plan))),
    )


def _find_marks(source: str) -> tuple[tuple[int, int], ...]:
    """Pair up the marked lines of each statement at the top of the module."""
    marked = tuple(
        number
        for number, line in enumerate(source.split("\n"), 1)
        if _MARK.search(line)
    )
    groups = (
        tuple(line for line in marked if _find_start(node) <= line <= _find_end(node))
        for node in ast.parse(source).body
    )

    return tuple((group[0], group[-1]) for group in groups if group)


def _find_range(
    movable: collections.abc.Iterable[_Movable], mark: tuple[int, int]
) -> _Split | None:
    """Move exactly the marked lines, if they can."""
    found = next(
        (item for item in movable if (item["start"], item["end"]) == mark), None
    )

    if found is None:
        return None

    operation = extract.Operation(
        *mark, tuple(found["inputs"]), tuple(found["outputs"])
    )

    return _Split(found["function"], (operation,), {})


def _ask_for_plans(
    paths: tuple[pathlib.Path, ...], *options: str
) -> list[tuple[_Split, ...]]:
    reports = (
        report
        for batch in itertools.batched(paths, _BATCH)
        for report in cli_report.lint((*_CLI, *options, *batch), cwd=_ROOT)
    )

    return [tuple(map(_read_finding, report["findings"])) for report in reports]


def _ask_by_topic(
    paths: tuple[pathlib.Path, ...],
) -> dict[pathlib.Path, tuple[_Split, ...]]:
    """Allow a line to move only in the topics about that."""
    allowed = tuple(path for path in paths if _is_reordering(path))
    others = tuple(path for path in paths if not _is_reordering(path))
    plans = (*_ask_for_plans(others), *_ask_for_plans(allowed, "--allow-reordering"))

    return dict(zip((*others, *allowed), plans, strict=True))


def _ask_for_ranges(paths: tuple[pathlib.Path, ...]) -> list[list[_Movable]]:
    lines = (
        line
        for batch in itertools.batched(paths, _BATCH)
        for line in subprocess.check_output(
            (*_RANGES, *batch), cwd=_ROOT, encoding="utf-8"
        ).splitlines()
    )

    return [json.loads(line) for line in lines]


# Writing the result


def _prefer(text: str, node: ast.stmt) -> str:
    """Take the text if it means the same as the tree."""
    try:
        is_same = ast.dump(ast.parse(text)) == ast.dump(ast.Module([node], []))
    except SyntaxError:
        is_same = False

    return text if is_same else ast.unparse(node)


def _add_true(lines: list[str], node: ast.Return) -> None:
    """Change ``return value`` to ``return True, value`` in the text."""
    value = node.value
    row, start = node.lineno - 1, node.col_offset + len("return")

    if value is None:
        lines[row] = f"{lines[row][:start]} True, None{lines[row][start:]}"

        return

    is_bare = isinstance(value, ast.Tuple) and value.lineno == value.end_lineno
    is_bare = is_bare and lines[row][value.col_offset] != "("

    if is_bare:
        end = value.end_col_offset or 0
        lines[row] = f"{lines[row][:end]}){lines[row][end:]}"

    opening = " True, (" if is_bare else " True, "
    lines[row] = lines[row][:start] + opening + lines[row][start + 1 :]


def _add_flag(body: str) -> str:
    """Say with each returned value that it is one to return."""
    header = "def helper():\n"
    text = header + textwrap.indent(textwrap.dedent(body), "    ")
    lines = text.split("\n")
    exits = (node for node in ast.walk(ast.parse(text)) if isinstance(node, ast.Return))

    for node in sorted(exits, key=lambda item: item.lineno, reverse=True):
        _add_true(lines, node)

    return "\n".join((*lines[1:], "    return False, None"))


def _write_function(
    helper: ast.FunctionDef | ast.AsyncFunctionDef, body: str, *, gives_back: bool
) -> str:
    """Put the moved lines into a function like the one in the tree."""
    keyword = "async def" if isinstance(helper, ast.AsyncFunctionDef) else "def"
    lines = [
        f"{keyword} {helper.name}({ast.unparse(helper.args)}):",
        textwrap.indent(textwrap.dedent(body), "    "),
    ]

    if gives_back:
        lines.append(f"    {ast.unparse(helper.body[-1])}")

    return _prefer("\n".join(lines), helper)


def _write(source: str, splits: tuple[_Split, ...]) -> str:
    """Put each helper right below the code that calls it."""
    lines = source.split("\n")
    parts: list[str] = []
    position = 0

    for index, node in enumerate(ast.parse(source).body):
        start, end = _find_start(node), _find_end(node)
        found = tuple(
            split for split in splits if start <= split.operations[0].start <= end
        )

        if not found:
            continue

        if len(found) > 1:
            raise ValueError(f"Lines {start}-{end} have two functions to split")

        writer = _Writer(source, found[0])
        parts.extend(lines[position : start - 1])
        helpers = writer.write_helpers()
        parts.append("\n\n\n".join((writer.write_caller(index, node), *helpers)))
        position = end

    return "\n".join((*parts, *lines[position:]))


def _write_expected(
    source: str, plans: tuple[_Split, ...], movable: collections.abc.Sequence[_Movable]
) -> str:
    """Carry out the best plans, or the ranges that the source asks about."""
    marks = _find_marks(source)
    asked = tuple(
        split for mark in marks if (split := _find_range(movable, mark)) is not None
    )
    spans = tuple(
        (_find_start(node), _find_end(node))
        for node in ast.parse(source).body
        if any(_find_start(node) <= start <= _find_end(node) for start, _ in marks)
    )
    others = tuple(
        split
        for split in plans
        if not any(start <= split.operations[0].start <= end for start, end in spans)
    )

    return _write(source, (*asked, *others))


def _remove_marks(path: pathlib.Path) -> str:
    source = _MARK.sub("", _read(path))

    if _MARK_TEXT in source:
        raise ValueError(f"{path} needs two spaces before each {_MARK_TEXT!r}")

    return source


def _copy_without_marks(path: pathlib.Path, target: pathlib.Path) -> pathlib.Path:
    """Write the file that wanna-split gets to see, with the same line numbers."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(_remove_marks(path), encoding="utf-8", newline="\n")

    return target


def _ask(
    paths: tuple[pathlib.Path, ...], sources: tuple[str, ...]
) -> tuple[tuple[tuple[_Split, ...], ...], tuple[list[_Movable], ...]]:
    """Get the plans for each file, and the ranges that can move if it has marks."""
    marked = tuple(
        path for path, source in zip(paths, sources, strict=True) if _find_marks(source)
    )
    movable = dict(zip(marked, _ask_for_ranges(marked), strict=True))

    by_topic = _ask_by_topic(paths)

    return (
        tuple(by_topic[path] for path in paths),
        tuple(movable.get(path, []) for path in paths),
    )


def _load(folder: pathlib.Path) -> tuple[_Fixture, ...]:
    """Ask wanna-split about every example."""
    pairs = (path for kind in _PAIRS for path in folder.glob(f"{kind}/*/before.py"))
    singles = (path for kind in _SINGLES for path in folder.glob(f"{kind}/*.py"))
    paths = tuple(sorted((*pairs, *singles)))
    sources = tuple(map(_read, paths))

    with tempfile.TemporaryDirectory() as temporary:
        copies = tuple(
            _copy_without_marks(path, pathlib.Path(temporary, path.relative_to(folder)))
            for path in paths
        )
        plans, ranges = _ask(copies, sources)

    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        results = tuple(pool.map(_write_expected, sources, plans, ranges, chunksize=8))

    kinds = map(_choose_kind, sources, results, plans)

    return tuple(map(_Fixture, paths, kinds, results))


def _main() -> None:
    """Report the files that are out of date, or write them again."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument(
        "folder", nargs="?", type=pathlib.Path, default=_TESTS, help="Has the folders."
    )
    parser.add_argument("--update", action="store_true", help="Write every after.py.")
    options = parser.parse_args()
    folder: pathlib.Path = options.folder.resolve()
    fixtures = _load(folder)

    if options.update:
        for fixture in fixtures:
            after = fixture.get_after()

            if after is not None:
                after.write_text(fixture.expected, encoding="utf-8", newline="\n")

    problems = tuple(
        f"{fixture.path.relative_to(folder).as_posix()} {problem}"
        for fixture in fixtures
        if (problem := fixture.find_problem())
    )
    print("\n".join((*problems, f"{len(fixtures)} topics, {len(problems)} wrong")))

    raise SystemExit(bool(problems))


if __name__ == "__main__":
    _main()
