"""Damage splits on purpose and count how often ``replay.compare`` notices.

``python -B sabotage.py wanna-split`` takes the same arguments as ``replay.py``. It
only looks at ranges that match when nobody interferes, and breaks each of them
in every way below. A check that never fails says nothing.

``swap``
    Two neighbors inside of the helper trade places.
``move``
    The call moves past the statement after it, or the one before it.
``input``, ``output``
    One name no longer goes in or comes out.
``cleanup``
    The range starts with a ``TemporaryDirectory`` that only the helper knows.

Some swaps change nothing, such as ``a = 0`` and ``b = []``. ``_is_harmless``
recognizes the obvious ones. What is left under ``missed`` is either harmless for
a better reason or a blind spot, so nobody should call it harmless.
"""

import ast
import collections
import collections.abc
import copy
import itertools
import time
import typing

import extract
import replay
import workers

_KINDS = ("swap", "move", "input", "output", "cleanup")

_SAMPLE = 25
_HIDDEN = "held = tempfile.TemporaryDirectory()\nheld.name"
_PLAIN = (
    *(ast.Constant, ast.Name, ast.expr_context),
    *(ast.List, ast.Tuple, ast.Set, ast.Dict),
)


class _Damage(typing.NamedTuple):
    """A program that is wrong, unless ``_is_harmless`` says otherwise."""

    kind: str
    rewrite: extract.Rewrite
    is_harmless: bool = False


class _Count(typing.NamedTuple):
    """What happened to one piece of damage."""

    kind: str
    outcome: str
    place: str


def _find_names(node: ast.AST, context: type[ast.expr_context]) -> frozenset[str]:
    return frozenset(
        item.id
        for item in ast.walk(node)
        if isinstance(item, ast.Name) and isinstance(item.ctx, context)
    )


def _does_nothing(node: ast.stmt) -> bool:
    """Recognize a docstring and a bare ``a: int``."""
    is_text = isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)

    return is_text or (isinstance(node, ast.AnnAssign) and node.value is None)


def _is_harmless(first: ast.stmt, second: ast.stmt, known: frozenset[str]) -> bool:
    """Check that two statements can trade places without anybody noticing.

    One of them may only name a plain value, such as ``a = []`` or ``a = b``
    where ``b`` is one of the ``known`` locals. The other must not use either.
    """
    for plain, other in ((first, second), (second, first)):
        if _does_nothing(plain):
            return True

        if not isinstance(plain, ast.Assign) or not all(
            isinstance(target, ast.Name) for target in plain.targets
        ):
            continue

        names = _find_names(plain, ast.Store)
        reads = _find_names(plain.value, ast.Load)
        others = {item.id for item in ast.walk(other) if isinstance(item, ast.Name)}
        is_plain = all(isinstance(item, _PLAIN) for item in ast.walk(plain.value))
        writes = _find_names(other, ast.Store) | _find_names(other, ast.Del)

        if is_plain and reads <= known and not names & others and not reads & writes:
            return True

    return False


def _find_call(
    function: ast.AST, helper: str
) -> tuple[list[ast.stmt], int] | None:
    """Find the block and position of the statement that calls the helper."""
    for node in ast.walk(function):
        for _, value in ast.iter_fields(node):
            if not isinstance(value, list):
                continue

            for index, item in enumerate(value):
                call = getattr(item, "value", None)
                call = call.value if isinstance(call, ast.YieldFrom) else call

                if (
                    isinstance(item, ast.stmt)
                    and isinstance(call, ast.Call)
                    and isinstance(call.func, ast.Name)
                    and call.func.id == helper
                ):
                    return value, index

    return None


def _find_locals(function: ast.AST) -> frozenset[str]:
    parameters = (node for node in ast.walk(function) if isinstance(node, ast.arg))

    return _find_names(function, ast.Store).union(item.arg for item in parameters)


def _swap(rewrite: extract.Rewrite, count: int) -> collections.abc.Iterator[_Damage]:
    """Trade each pair of neighbors among the first ``count`` in the helper."""
    known = _find_locals(rewrite.original)

    for index in range(count - 1):
        damaged = copy.deepcopy(rewrite)
        body = damaged.helpers[0].body
        body[index], body[index + 1] = body[index + 1], body[index]
        pair = body[index], body[index + 1]

        yield _Damage("swap", damaged, _is_harmless(*pair, known))


def _move(rewrite: extract.Rewrite) -> collections.abc.Iterator[_Damage]:
    """Let the call and a neighbor trade places."""
    known = _find_locals(rewrite.original)

    for step in (-1, 1):
        damaged = copy.deepcopy(rewrite)
        found = _find_call(damaged.caller, damaged.helpers[0].name)

        if found is None or not 0 <= found[1] + step < len(found[0]):
            continue

        block, index = found
        block[index], block[index + step] = block[index + step], block[index]
        pair = block[index], block[index + step]

        yield _Damage("move", damaged, _is_harmless(*pair, known))


def _hide_folder(rewrite: extract.Rewrite) -> _Damage:
    """Add the same object to the original and to the helper.

    The end of the helper does no harm if the function ends along with it.
    """
    damaged = copy.deepcopy(rewrite)
    place = damaged.moved[0]

    for node in ast.walk(damaged.original):
        for _, value in ast.iter_fields(node):
            if isinstance(value, list) and any(item is place for item in value):
                value[value.index(place) : value.index(place)] = _make_folder(place)

    damaged.helpers[0].body[:0] = _make_folder(place)

    return _Damage("cleanup", damaged, not damaged.ends)


def _make_folder(place: ast.stmt) -> list[ast.stmt]:
    statements = ast.parse(_HIDDEN).body

    for node in itertools.chain.from_iterable(map(ast.walk, statements)):
        ast.copy_location(node, place)

    return statements


def _drop_names(
    source: str, function: str, operation: extract.Operation
) -> collections.abc.Iterator[_Damage]:
    """Leave out one input or output at a time."""
    for kind, names in (("input", operation.inputs), ("output", operation.outputs)):
        for name in names:
            rest = tuple(item for item in names if item != name)
            changed = (
                operation._replace(inputs=rest)
                if kind == "input"
                else operation._replace(outputs=rest)
            )

            try:
                yield _Damage(kind, extract.rewrite(source, function, (changed,)))
            except extract.Refused:
                continue


def _damage(
    source: str, function: str, operation: extract.Operation
) -> collections.abc.Iterator[_Damage]:
    """Break one good range in every way."""
    rewrite = extract.rewrite(source, function, (operation,))
    body = rewrite.helpers[0].body

    yield from _swap(rewrite, len(body) - bool(operation.outputs))

    yield from _move(rewrite)

    yield from _drop_names(source, function, operation)

    yield _hide_folder(rewrite)


def _judge(damage: _Damage) -> str:
    """Name what became of the damage, without calling anything unclear missed."""
    try:
        kind = replay.compare(damage.rewrite).kind
    except SyntaxError:
        return "noticed"

    if kind == replay.DIFFERENT:
        return "noticed"

    if kind != replay.MATCHED:
        return "not run"

    return "harmless" if damage.is_harmless else "missed"


def _try_suggestion(suggestion: extract.Suggestion) -> tuple[_Count, ...]:
    """Break every range of a plan that is fine on its own."""
    replay.prepare_process()
    source = suggestion.path.read_text(encoding="utf8")
    counts: list[_Count] = []

    for operation in (
        item._replace(children=())
        for outer in suggestion.operations
        for item in outer.flatten()
    ):
        try:
            rewrite = extract.rewrite(source, suggestion.function, (operation,))
        except extract.Refused:
            continue

        # Advice adds statements of its own, which nobody has to leave alone.
        if operation.advice or replay.compare(rewrite).kind != replay.MATCHED:
            continue

        place = f"{suggestion.path}:{operation} {suggestion.function}"
        counts.extend(
            _Count(damage.kind, _judge(damage), place)
            for damage in _damage(source, suggestion.function, operation)
        )

    return tuple(counts)


def _measure(
    suggestions: collections.abc.Sequence[extract.Suggestion],
) -> tuple[_Count, ...]:
    """Break the ranges of many plans at once."""
    answers = workers.run(_try_suggestion, suggestions)
    errors = [answer.error for answer in answers if answer.value is None]

    if errors:
        raise RuntimeError(f"{len(errors)} plans gave no answer. {errors[0]}")

    return tuple(itertools.chain.from_iterable(answer.value or () for answer in answers))


def _show(title: str, counts: tuple[_Count, ...]) -> None:
    """Print how much of each kind of damage was noticed."""
    print(title)

    for kind in _KINDS:
        outcomes = collections.Counter(
            count.outcome for count in counts if count.kind == kind
        )
        real = outcomes["noticed"] + outcomes["missed"]
        rate = f"{outcomes['noticed'] / real:.1%}" if real else "nothing to notice"
        print(
            f"  {kind}: {outcomes.total()} tried, {outcomes['noticed']} noticed, "
            f"{outcomes['missed']} missed, {outcomes['harmless']} harmless, "
            f"{outcomes['not run']} not run ({rate})"
        )


def _main() -> None:
    """Measure the known code and the unfamiliar code apart from each other."""
    started = time.monotonic()
    options = replay.parse_options(__doc__.split("\n", 1)[0], sample=_SAMPLE)

    for title, sources in options.groups:
        suggestions = tuple(
            itertools.chain.from_iterable(
                replay.draw(options.command, source, options.sample).suggestions
                for source in sources
            )
        )

        if suggestions:
            _show(f"{title}, {len(suggestions)} plans", _measure(suggestions))

    print(f"{time.monotonic() - started:.0f} seconds")


if __name__ == "__main__":
    _main()
