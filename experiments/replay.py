"""Carry out wanna-split's suggestions on real code and check that nothing moves.

``python -B replay.py wanna-split`` asks the wanna-split executable about the
snippets in ``cases``, ``holdout`` and ``tests``. ``--known`` adds the pinned projects of
``fresh_sample.py``, and ``--fetch`` downloads them first. Any folder on the
command line is unfamiliar code. It gets a result of its own, since wanna-split's
rules were developed on the known code.

Every suggested range has to pass three checks.

1. ``place``: it is a run of whole statements from one block, and a single call
   takes its place. Putting the helper's body back gives the original function.
   So the statements keep their order.
2. ``static``: ``extract.check`` follows every path and finds no value that gets
   lost on the way in or out.
3. ``replay``: the function does the same things in the same order before and
   after, with fakes for everything outside of it. See ``recorder.py``.

With ``--allow-reordering``, a suggestion may move one statement out of the way
first. That step gets checks of its own, from the original function to the one
with the statement at its new place. Everything else has to stay in order. If
wanna-split calls the move proven safe, no run may tell the two apart. If it asks
for a review, a difference is only counted. The split is then compared with the
reordered function, and has to pass all three checks either way.

A range only passes the third check if the runs started each of its statements
and one of them got past the range to whatever follows. Otherwise it counts as
partly run or never run. Both mean that nobody knows. This samples the runs, so
it can prove a range wrong but not right.

Nothing here imports the modules. Single functions run among the fakes, in a
process that ends when its time is up.
``sabotage.py`` shows what these checks are worth.
"""

import argparse
import ast
import collections
import collections.abc
import copy
import hashlib
import itertools
import pathlib
import subprocess
import sys
import time
import typing
import warnings
from concurrent.futures import ThreadPoolExecutor

import extract
import fresh_sample
import recorder
import routes
import workers

# Runs that go anywhere, and then runs that head for a certain statement.
_FREE_RUNS = 16
_DIRECTED_RUNS = 16
_MOST_RUNS = 120
_BATCH = 40
_SNIPPETS = ("cases", "holdout")
# Functions of several thousand lines make deep trees.
_RECURSION_LIMIT = 5000

MATCHED = "matched"
_PARTLY_RUN = "partly run"
_NEVER_RUN = "never run"
DIFFERENT = "different"
_UNSUPPORTED = "not carried out"


class Verdict(typing.NamedTuple):
    """What the runs say about one rewrite. Only ``MATCHED`` is good news."""

    kind: str
    detail: str = ""


class Source(typing.NamedTuple):
    """Some modules that belong together."""

    title: str
    folder: pathlib.Path
    paths: tuple[pathlib.Path, ...]


class Sample(typing.NamedTuple):
    """The suggestions for one source that take part, and what was left out."""

    source: Source
    unreadable: int
    plans: int
    suggestions: tuple[extract.Suggestion, ...]


class Options(typing.NamedTuple):
    """What to check. ``groups`` are the known sources and the other folders."""

    command: tuple[str, ...]
    groups: tuple[tuple[str, tuple[Source, ...]], ...]
    sample: int


class _Move(typing.NamedTuple):
    """What the checks say about one statement that leaves its range first."""

    place: str
    is_proven: bool
    # Whether everything else is still in order.
    is_alone: bool
    verdict: Verdict


class _Report(typing.NamedTuple):
    """What the three checks say about one plan."""

    ranges: int
    in_place: int = 0
    problems: tuple[str, ...] = ()
    # One for each range by itself. ``whole`` is for all of them together.
    verdicts: tuple[tuple[str, Verdict], ...] = ()
    whole: tuple[tuple[str, Verdict], ...] = ()
    moves: tuple[_Move, ...] = ()
    # Why the checks gave no answer at all.
    error: str = ""


# Comparing two functions


class _DropFlag(ast.NodeTransformer):
    """Take out the ``True`` that says to return a value."""

    def visit_Return(self, node: ast.Return) -> ast.Return:
        """Keep only the value, if the original had one."""
        if isinstance(node.value, ast.Tuple):
            value = node.value.elts[1]
            is_added = isinstance(value, ast.Constant) and value.kind == extract.ADDED
            node.value = None if is_added else value

        return node

    def _skip(self, node: ast.stmt) -> ast.stmt:
        return node

    visit_FunctionDef = visit_AsyncFunctionDef = visit_ClassDef = _skip


class _PutBack(ast.NodeTransformer):
    """Replace the call of each helper with the statements inside of it."""

    def __init__(self, helpers: tuple[ast.stmt, ...]) -> None:
        self._helpers = {
            item.name: item for item in helpers if isinstance(item, ast.FunctionDef)
        }
        self._test = ""

    def _find(self, node: ast.AST | None) -> list[ast.stmt] | None:
        """Get the body of the helper that an expression calls."""
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
            return None

        helper = self._helpers.get(node.func.id)

        if helper is None:
            return None

        body = ast.Module(copy.deepcopy(helper.body), [])

        return typing.cast("ast.Module", self.visit(body)).body

    def visit_Assign(self, node: ast.Assign) -> ast.AST | list[ast.stmt] | None:
        """Drop the ``return`` that hands the outputs over, or other additions."""
        body = self._find(node.value)

        if body is None:
            return None if node.type_comment == extract.ADDED else node

        target, last = node.targets[0], body[-1]

        given = last.value if isinstance(last, ast.Return) else None

        if given and ast.unparse(given) == ast.unparse(target):
            return body[:-1]

        names = [item.id for item in ast.walk(target) if isinstance(item, ast.Name)]
        flag = names[0] if len(names) > 1 else None
        self._test = ast.dump(extract.Early(names[-1], flag).write_test())

        return [_DropFlag().visit(item) for item in body[:-1]] if flag else body

    def visit_If(self, node: ast.If) -> ast.AST | None:
        """Drop the test that returns early with the result of a helper."""
        if ast.dump(node) == self._test:
            self._test = ""

            return None

        return self.generic_visit(node)

    def visit_Expr(self, node: ast.Expr) -> ast.AST | list[ast.stmt]:
        """This helper gives nothing back, or it is a generator."""
        value = node.value
        value = value.value if isinstance(value, ast.YieldFrom) else value

        return self._find(value) or node

    def visit_Return(self, node: ast.Return) -> ast.AST | list[ast.stmt]:
        """This helper ends the function with a ``return`` of its own."""
        return self._find(node.value) or node


class _JoinStore(ast.NodeTransformer):
    """Join ``result = c`` and ``a[b] = result``, which ``extract`` took apart."""

    def __init__(self) -> None:
        self._values: list[ast.expr] = []

    def visit_Assign(self, node: ast.Assign) -> ast.AST | None:
        """Hold the value back until the next store takes it."""
        target, value = node.targets[0], node.value

        if isinstance(target, ast.Name) and target.id == extract.RESULT:
            self._values.append(value)

            return None

        if isinstance(value, ast.Name) and value.id == extract.RESULT:
            node.value = self._values.pop()

        return node


class _Drop(ast.NodeTransformer):
    """Leave out the statement at one place."""

    def __init__(self, place: routes.Place) -> None:
        self._place = place

    def visit(self, node: ast.AST) -> ast.AST | None:
        """Look at every statement and go on inside of the others."""
        if isinstance(node, ast.stmt) and routes.find_place(node) == self._place:
            return None

        return self.generic_visit(node)


def _moves_alone(rewrite: extract.Rewrite) -> bool:
    """Check that one statement has moved and the others are still in order."""
    drop = _Drop(routes.find_place(rewrite.moved[0]))
    before, after = (
        ast.dump(typing.cast("ast.FunctionDef", drop.visit(copy.deepcopy(function))))
        for function in (rewrite.original, rewrite.caller)
    )

    return before == after and ast.dump(rewrite.original) != ast.dump(rewrite.caller)


def _is_in_place(rewrite: extract.Rewrite) -> bool:
    """Check that the same statements are left in the same order."""
    restored = _PutBack(rewrite.helpers).visit(copy.deepcopy(rewrite.caller))

    return ast.dump(_JoinStore().visit(restored)) == ast.dump(rewrite.original)


def _describe_difference(
    before: recorder.Outcome, after: recorder.Outcome
) -> str | None:
    """Find the first thing that is not the same. A cut log ends anywhere."""
    is_cut = before.is_cut or after.is_cut
    pairs: collections.abc.Iterable[tuple[str, str]] = (
        zip(before.events, after.events, strict=False)
        if is_cut
        else itertools.zip_longest(before.events, after.events, fillvalue="nothing")
    )

    for number, (old, new) in enumerate(pairs, start=1):
        if old != new:
            return f"event {number} was '{old}' and is now '{new}'"

    if is_cut:
        return None

    if before.result != after.result:
        return f"the function {before.result!r} and now {after.result!r}"

    if before.releases != after.releases:
        old_places, new_places = (
            ", ".join(f"{label} after event {at}" for label, at in item) or "at the end"
            for item in (before.releases, after.releases)
        )

        return f"an object cleans up {new_places} instead of {old_places}"

    return None


def compare(rewrite: extract.Rewrite) -> Verdict:
    """Run both versions with one seed after another.

    It stops as soon as each statement of the ranges has started and some run has
    left each range, but it always makes ``_DIRECTED_RUNS``. These head for what is
    still missing, or else for a statement that reads a result of the ranges. A run
    that was cut short does not count.
    """
    name = rewrite.original.name
    ends = frozenset(map(routes.find_end, rewrite.ends))
    needed = ends.union(map(routes.find_place, rewrite.moved))
    risky = routes.find_risky(rewrite.original)
    original = recorder.instrument([copy.deepcopy(rewrite.original)], risky, ends)
    changed = recorder.instrument(
        copy.deepcopy([rewrite.caller, *rewrite.helpers]), risky
    )
    targets = (*routes.find_readers(rewrite.original, rewrite.moved), *sorted(needed))
    reached: frozenset[routes.Place] = frozenset()
    route = routes.Route()

    for seed in range(_MOST_RUNS):
        if seed >= _FREE_RUNS:
            missing = sorted(needed - reached)

            if not missing and seed >= _FREE_RUNS + _DIRECTED_RUNS:
                break

            goals = missing or targets
            route = routes.find_route(rewrite.original, goals[seed % len(goals)])

        before = recorder.observe(original, name, seed, route)
        after = recorder.observe(changed, name, seed, route)
        difference = _describe_difference(before, after)

        if difference:
            return Verdict(DIFFERENT, f"with seed {seed}, {difference}")

        if not before.is_cut:
            reached |= before.reached

    if needed <= reached:
        return Verdict(MATCHED)

    lines = sorted({line for line, _ in needed - reached - ends})
    kind = _PARTLY_RUN if needed & reached else _NEVER_RUN
    where = f"ran lines {lines}" if lines else "got past the range"

    return Verdict(kind, f"no complete run {where}")


# Checking suggestions


def _try_rewrite(
    suggestion: extract.Suggestion, operations: tuple[extract.Operation, ...]
) -> tuple[bool, Verdict] | None:
    """Check one program for its order and its behavior, unless it is refused."""
    source = suggestion.path.read_text(encoding="utf8")

    try:
        rewrite = extract.rewrite(source, suggestion.function, operations)
    except extract.Unsupported as error:
        return False, Verdict(_UNSUPPORTED, str(error))
    except extract.Refused:
        # ``extract.check`` reports the reason.
        return None

    return _is_in_place(rewrite), compare(rewrite)


def _try_move(
    suggestion: extract.Suggestion, operation: extract.Operation
) -> _Move | None:
    """Check the statement that leaves a range, before anything else happens."""
    if operation.reorder is None:
        return None

    source = suggestion.path.read_text(encoding="utf8")

    try:
        rewrite = extract.reorder(source, suggestion.function, operation)
    except extract.Refused:
        # ``extract.check`` reports the reason.
        return None

    return _Move(
        f"{suggestion.path}:{operation} {suggestion.function}",
        operation.reorder.is_proven,
        _moves_alone(rewrite),
        compare(rewrite),
    )


def _check(suggestion: extract.Suggestion) -> _Report:
    """Check each range of a plan by itself, and then all of them together."""
    prepare_process()
    operations = tuple(
        item for outer in suggestion.operations for item in outer.flatten()
    )
    place = f"{suggestion.path}:{{}} {suggestion.function}"
    problems = tuple(
        f"{place.format(operation)}: {problem.text}"
        for operation, problem in extract.check(suggestion)
        if problem.harmful
    )
    single = tuple(
        (operation, _try_rewrite(suggestion, (operation._replace(children=()),)))
        for operation in operations
    )
    verdicts = tuple(
        (place.format(operation), result[1]) for operation, result in single if result
    )
    whole = (
        _try_rewrite(suggestion, suggestion.operations) if len(operations) > 1 else None
    )

    return _Report(
        len(operations),
        sum(bool(result and result[0]) for _, result in single),
        problems,
        verdicts,
        ((place.format("whole plan"), whole[1]),) if whole else (),
        tuple(filter(None, (_try_move(suggestion, item) for item in operations))),
    )


# Finding suggestions


def _find_modules(folder: pathlib.Path) -> Source:
    """List the modules that belong to a folder, without installed packages."""
    if (folder / ".git").exists():
        listed = subprocess.check_output(
            ("git", "-C", folder, "ls-files", "-z", "*.py"), encoding="utf8"
        )
        paths = [folder / name for name in listed.split("\0") if name]
    else:
        paths = [
            path
            for path in folder.rglob("*.py")
            if "site-packages" not in path.relative_to(folder).parts
        ]

    found = tuple(sorted(path for path in paths if path.is_file()))

    return Source(folder.name, folder, found)


def _find_snippets() -> tuple[Source, ...]:
    """List the examples of this repository, which need no download."""
    here = pathlib.Path(__file__).resolve().parent
    tests = here.parent / "tests"
    examples = (*tests.glob("*/*/before.py"), *tests.glob("*/*.py"))

    return (
        *(_find_modules(here / name) for name in _SNIPPETS),
        Source(tests.name, tests, tuple(sorted(examples))),
    )


def _suggest(
    command: tuple[str, ...], paths: tuple[pathlib.Path, ...]
) -> tuple[int, tuple[extract.Suggestion, ...]]:
    """Ask about some files at once. Count the files that wanna-split cannot read."""
    try:
        return 0, extract.suggest(command, paths)
    except subprocess.CalledProcessError:
        if len(paths) == 1:
            return 1, ()

    counts, found = zip(*(_suggest(command, (path,)) for path in paths), strict=True)

    return sum(counts), tuple(itertools.chain.from_iterable(found))


def _rank(folder: pathlib.Path, suggestion: extract.Suggestion) -> str:
    """Order suggestions in a way that only depends on what they say."""
    path = suggestion.path.relative_to(folder).as_posix()
    parts = (path, suggestion.function, *map(str, suggestion.operations))

    return hashlib.sha256("; ".join(parts).encode()).hexdigest()


def draw(command: tuple[str, ...], source: Source, size: int) -> Sample:
    """Pick up to ``size`` plans, or all with 0. The choice is always the same."""
    batches = tuple(itertools.batched(source.paths, _BATCH))

    with ThreadPoolExecutor(8) as pool:
        answers = tuple(pool.map(lambda batch: _suggest(command, batch), batches))

    suggestions = tuple(itertools.chain.from_iterable(found for _, found in answers))
    ranked = sorted(suggestions, key=lambda item: _rank(source.folder, item))

    return Sample(
        source,
        sum(count for count, _ in answers),
        len(suggestions),
        tuple(ranked[:size] if size else ranked),
    )


# The command line


def _make_parser(description: str, sample: int) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("executable", help="The wanna-split program to ask.")
    parser.add_argument(
        "folders",
        nargs="*",
        type=pathlib.Path,
        help="Unfamiliar code. Only tracked files count in a repository.",
    )
    parser.add_argument(
        "--allow-reordering",
        action="store_true",
        help="Ask for suggestions that move a statement out of the way, too.",
    )
    parser.add_argument(
        "--known", action="store_true", help="Add the projects of fresh_sample.py."
    )
    parser.add_argument(
        "--fetch", action="store_true", help="Download the known projects first."
    )
    parser.add_argument(
        "--sources", type=pathlib.Path, help="Keep the known projects in here."
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=sample,
        help="Check this many plans per folder or project, or all with 0.",
    )

    return parser


def _find_known(options: argparse.Namespace) -> tuple[Source, ...]:
    """List the snippets, and the pinned projects if somebody asks for them."""
    if not options.known and not options.fetch:
        return _find_snippets()

    projects = fresh_sample.find_known(options.sources, fetch=options.fetch)

    return (*_find_snippets(), *itertools.starmap(Source, projects))


def parse_options(description: str, sample: int) -> Options:
    """Read which wanna-split to ask about which code."""
    options = _make_parser(description, sample).parse_args()
    others = tuple(map(_find_modules, options.folders))
    groups = (("Known code", _find_known(options)), ("Unfamiliar code", others))

    command = (extract.find_program(options.executable),)
    flags = ("--allow-reordering",) if options.allow_reordering else ()

    return Options((*command, *flags), groups, options.sample)


def prepare_process() -> None:
    """Get a process ready for large functions and sloppy code."""
    sys.setrecursionlimit(_RECURSION_LIMIT)
    warnings.simplefilter("ignore", SyntaxWarning)
    # A run that ends early leaves coroutines behind.
    warnings.simplefilter("ignore", RuntimeWarning)


def _check_all(samples: tuple[Sample, ...]) -> tuple[tuple[_Report, ...], ...]:
    """Check every sample at once and give the reports back per sample."""
    suggestions = [item for sample in samples for item in sample.suggestions]
    answers = workers.run(_check, suggestions)
    reports = (
        answer.value
        if answer.value is not None
        else _Report(
            sum(len(operation.flatten()) for operation in item.operations),
            error=f"{item.path} {item.function}: {answer.error}",
        )
        for item, answer in zip(suggestions, answers, strict=True)
    )

    return tuple(
        tuple(itertools.islice(reports, len(sample.suggestions))) for sample in samples
    )


def _count(verdicts: collections.abc.Iterable[tuple[str, Verdict]]) -> str:
    counts = collections.Counter(verdict.kind for _, verdict in verdicts)
    kinds = (MATCHED, _PARTLY_RUN, _NEVER_RUN, _UNSUPPORTED, DIFFERENT)

    return ", ".join(f"{counts[kind]} {kind}" for kind in kinds)


def _show(
    title: str, samples: tuple[Sample, ...], reports: tuple[_Report, ...]
) -> None:
    """Print what the checks say about one or more sources."""
    ranges = sum(report.ranges for report in reports)
    in_place = sum(report.in_place for report in reports)
    problems = sum(len(report.problems) for report in reports)
    errors = sum(bool(report.error) for report in reports)
    files = sum(len(sample.source.paths) for sample in samples)
    unreadable = sum(sample.unreadable for sample in samples)
    plans = sum(sample.plans for sample in samples)
    print(
        f"{title}: {files} files ({unreadable} unreadable), "
        f"{len(reports)} of {plans} plans ({errors} unanswered), {ranges} ranges\n"
        f"  place:  {in_place} of {ranges} are whole statements, still in order\n"
        f"  static: {problems} problems\n"
        f"  replay: {_count(item for report in reports for item in report.verdicts)}\n"
        f"  plans:  {_count(item for report in reports for item in report.whole)}"
    )
    _show_moves(reports)


def _show_moves(reports: tuple[_Report, ...]) -> None:
    """Print what happens to the statements that leave their range first."""
    moves = tuple(itertools.chain.from_iterable(report.moves for report in reports))

    for title, is_proven in (("proven safe", True), ("needs review", False)):
        group = tuple(move for move in moves if move.is_proven == is_proven)

        if group:
            verdicts = _count((move.place, move.verdict) for move in group)
            print(f"  moves:  {len(group)} {title}: {verdicts}")


def _list_failures(reports: tuple[_Report, ...]) -> tuple[str, ...]:
    """Explain everything that is wrong."""
    return tuple(
        itertools.chain(
            (f"no answer: {report.error}" for report in reports if report.error),
            (f"static: {text}" for report in reports for text in report.problems),
            (
                f"replay: {place}: {verdict.detail}"
                for report in reports
                for place, verdict in (*report.verdicts, *report.whole)
                if verdict.kind == DIFFERENT
            ),
            (
                f"move: {move.place}: {move.verdict.detail or 'others moved too'}"
                for report in reports
                for move in report.moves
                if not move.is_alone
                or (move.is_proven and move.verdict.kind == DIFFERENT)
            ),
        )
    )


def _check_group(
    title: str, command: tuple[str, ...], sources: tuple[Source, ...], size: int
) -> bool:
    """Print each source and then the whole group. ``True`` means all is well."""
    samples = tuple(draw(command, source, size) for source in sources)
    answers = _check_all(samples)
    everything = tuple(itertools.chain.from_iterable(answers))

    for name, part, reports in (
        *(
            (sample.source.title, (sample,), reports)
            for sample, reports in zip(samples, answers, strict=True)
        ),
        (f"{title} in total", samples, everything),
    ):
        _show(name, part, reports)

    failures = _list_failures(everything)

    for text in failures:
        print(f"    {text}")

    return not failures


def _main() -> None:
    """Check each group and fail if any suggestion is wrong."""
    started = time.monotonic()
    options = parse_options(__doc__.split("\n", 1)[0], sample=0)
    results = tuple(
        _check_group(title, options.command, sources, options.sample)
        for title, sources in options.groups
        if sources
    )
    print(f"{time.monotonic() - started:.0f} seconds")

    raise SystemExit(not all(results))


if __name__ == "__main__":
    _main()
