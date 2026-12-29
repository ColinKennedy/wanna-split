"""Inline helpers of real functions in bulk, to tune and test the planner.

    python -B experiments/corpus.py ../rez/src ../rez_developer_packages --out runs/corpus

Every function of the given folders that calls helpers from its own module
takes part, as long as ``inline.py`` knows how to expand at least one of them.
The lines that the helpers' bodies fill are the boundaries that the author
chose. Nothing here runs the linter or the functions.

A pasted body must not give itself away. A line such as ``path = folder`` at
its start or ``found = output`` at its end would only be there because of the
inliner, and weights fitted to it would be worthless on code that people
wrote. So a parameter takes the name or value of its argument, and a returned
local takes the name that the caller gives it. A helper that would still need
such a line stays a call.

Modules are divided between ``tune`` and ``confirm`` by their path, so a
function never has a sibling on the other side. Fit weights on ``tune`` alone.
The functions of ``cases`` and ``holdout`` stay out of both.
"""

import argparse
import ast
import collections
import concurrent.futures
import copy
import dataclasses
import hashlib
import json
import pathlib
import re
import textwrap
from typing import cast

import inline

_HERE = pathlib.Path(__file__).parent
_IGNORED = re.compile(
    r"(^|/)(tests?|vendor|site-packages|__pycache__|build|\.git)(/|$)|(^|/)test_"
)
_FEWEST_HELPER_LINES = 3
_FEWEST_CALLER_STATEMENTS = 3
_MOST_LINES = 160
_CONFIRM_SHARE = 0.4
_NAMELESS = re.compile(r"Name the result with '# inline: (\w+) =>")


@dataclasses.dataclass(frozen=True)
class _Sample:
    """One function with its helpers expanded, and as the author left it."""

    name: str
    module: str
    source: str
    reference: str
    expected: tuple[tuple[int, int], ...]


_Member = tuple[ast.Module | ast.ClassDef, ast.FunctionDef]


def _body(function: ast.FunctionDef) -> list[ast.stmt]:
    has_docstring = ast.get_docstring(function, clean=False) is not None

    return function.body[has_docstring:]


def _count_lines(function: ast.FunctionDef) -> int:
    body = _body(function)

    if not body:
        return 0

    return cast("int", body[-1].end_lineno) - body[0].lineno + 1


def _reserved_names() -> frozenset[str]:
    """Name every function that another evaluation already uses."""
    paths = (*_HERE.glob("cases/*/*.py"), *_HERE.glob("holdout/*/*/source.py"))

    return frozenset(
        node.name
        for path in paths
        for node in ast.walk(ast.parse(path.read_text(encoding="utf8")))
        if isinstance(node, ast.FunctionDef)
    )


def _write_reference(
    entry: "_Member", helpers: list["_Member"], notes: list[str]
) -> str:
    """Put the entry point first, along with the class that it needs."""
    owner, function = entry
    nodes: list[ast.stmt] = [function]

    if isinstance(owner, ast.ClassDef):
        methods = [helper for home, helper in helpers if home is owner]
        nodes = [
            ast.ClassDef(owner.name, [], [], [function, *methods], [], type_params=[])
        ]
        helpers = [pair for pair in helpers if pair[0] is not owner]

    nodes.extend(helper for _, helper in helpers)

    return "\n".join([*notes, "\n\n\n".join(map(ast.unparse, nodes)), ""])


class _Substitute(ast.NodeTransformer):
    """Write arguments and results the way the caller spells them."""

    def __init__(self, values: dict[str, ast.expr]) -> None:
        self._values = values

    def visit_Name(self, node: ast.Name) -> ast.expr:
        """Replace a parameter or rename a local."""
        value = self._values.get(node.id)

        if value is None:
            return node

        if isinstance(value, ast.Name):
            return ast.Name(value.id, node.ctx)

        return copy.deepcopy(value)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.AST:
        """Rename ``except ... as name``, which is a plain string in the tree."""
        value = self._values.get(node.name or "")
        node.name = value.id if isinstance(value, ast.Name) else node.name

        return self.generic_visit(node)


def _is_plain(value: ast.expr) -> bool:
    """Check for a value that people write in place, such as ``self.root``."""
    while isinstance(value, ast.Attribute):
        value = value.value

    return isinstance(value, (ast.Name, ast.Constant))


def _decides(function: ast.FunctionDef, name: str) -> bool:
    """Check if a condition reads ``name``. Nobody writes ``if None is None``."""
    tests = (ast.BoolOp, ast.Compare, ast.UnaryOp, ast.FormattedValue)

    return any(
        isinstance(inner, ast.Name) and inner.id == name
        for node in ast.walk(function)
        for test in (node if isinstance(node, tests) else getattr(node, "test", None),)
        if test is not None
        for inner in ast.walk(test)
    )


def _match_arguments(
    helper: ast.FunctionDef, call: ast.Call
) -> dict[str, ast.expr] | None:
    """Pair each parameter with the argument or default that it receives."""
    arguments = helper.args

    if arguments.vararg or arguments.kwarg or arguments.posonlyargs:
        return None

    if any(isinstance(value, ast.Starred) for value in call.args) or any(
        keyword.arg is None for keyword in call.keywords
    ):
        return None

    formals = [item.arg for item in arguments.args]
    defaults = dict(zip(reversed(formals), reversed(arguments.defaults)))
    defaults.update(
        (item.arg, default)
        for item, default in zip(arguments.kwonlyargs, arguments.kw_defaults)
        if default is not None
    )
    is_static = any(
        ast.unparse(item) == "staticmethod" for item in helper.decorator_list
    )

    if isinstance(call.func, ast.Attribute) and not is_static:
        formals = formals[1:]

    given = dict(zip(formals, call.args))
    given.update((cast("str", keyword.arg), keyword.value) for keyword in call.keywords)

    return {**defaults, **given}


def _returned_locals(helper: ast.FunctionDef) -> tuple[str, ...]:
    """Name the locals that every ``return`` gives back, if they agree."""
    values = {
        ast.unparse(node.value) if node.value else ""
        for node in _own_nodes(helper)
        if isinstance(node, ast.Return)
    }

    if len(values) != 1:
        return ()

    value = ast.parse(values.pop() or "None", mode="eval").body
    items = value.elts if isinstance(value, ast.Tuple) else [value]
    names = tuple(item.id for item in items if isinstance(item, ast.Name))

    return names if len(names) == len(items) else ()


def _own_nodes(function: ast.FunctionDef) -> list[ast.AST]:
    """Walk a function without entering the functions inside of it."""
    pending: list[ast.AST] = list(function.body)
    found: list[ast.AST] = []

    while pending:
        node = pending.pop()
        found.append(node)

        if not isinstance(node, inline.SCOPES):
            pending.extend(ast.iter_child_nodes(node))

    return found


def _find_targets(function: ast.FunctionDef, call: ast.Call) -> tuple[str, ...]:
    """Name what the caller assigns the result of ``call`` to."""
    for node in ast.walk(function):
        if isinstance(node, ast.Assign) and node.value is call:
            target = node.targets[0]
            items = target.elts if isinstance(target, ast.Tuple) else [target]
            names = tuple(item.id for item in items if isinstance(item, ast.Name))

            return names if len(names) == len(items) == len(set(names)) else ()

    return ()


def _blend(
    entry: "_Member", helper: "_Member"
) -> tuple["_Member", "_Member", str | None] | None:
    """Rewrite one helper and its call so that no line is left to connect them.

    Returns the new entry point, the new helper and a name for the result if
    the call sits inside of a larger expression.
    """
    # Copying the owners as well would copy the whole module every time.
    caller, function = copy.deepcopy(entry[1]), copy.deepcopy(helper[1])
    (call,) = (
        node for node in ast.walk(caller) if inline.called_name(node) == function.name
    )
    given = _match_arguments(function, cast("ast.Call", call))

    if given is None or any(
        isinstance(node, inline.SCOPES) for node in ast.walk(ast.Module(function.body))
    ):
        return None

    names = inline.inspect_names(function)
    stored = {
        node.id
        for node in ast.walk(function)
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load)
    }
    values = {}

    for name, value in given.items():
        is_constant = isinstance(value, ast.Constant)

        if (
            name in stored
            or not _is_plain(value)
            or (is_constant and _decides(function, name))
        ):
            return None

        taken = {node.id for node in ast.walk(value) if isinstance(node, ast.Name)}

        if (taken - set(given)) & names.bound:
            return None

        values[name] = value

    returned = _returned_locals(function)
    targets = _find_targets(caller, cast("ast.Call", call))
    result = None
    ends_in_local = set(returned) & (names.bound - set(given))

    if targets and len(targets) == len(returned) == len(ends_in_local):
        others = (names.bound | names.free) - set(returned)

        if others & set(targets) or len(set(returned)) != len(returned):
            return None

        values.update(zip(returned, map(ast.Name, targets)))
    elif ends_in_local and len(returned) == 1 and not targets:
        result = returned[0]
    elif ends_in_local:
        return None

    # The surviving parameters are names that the caller already uses.
    parameters = sorted(
        {
            value.id
            for name, value in values.items()
            if name in given and isinstance(value, ast.Name)
        }
    )
    _Substitute(values).visit(ast.Module(function.body))
    receiver = function.args.args[:1] if isinstance(cast("ast.Call", call).func, ast.Attribute) else []
    is_static = any(
        ast.unparse(item) == "staticmethod" for item in function.decorator_list
    )
    receiver = [] if is_static else receiver
    function.args = ast.arguments(
        [], [*receiver, *map(ast.arg, parameters)], None, [], [], None, []
    )
    rewritten = cast("ast.Call", call)
    rewritten.args = [ast.Name(name, ast.Load()) for name in parameters]
    rewritten.keywords = []

    return (entry[0], caller), (helper[0], function), result


def _expand(
    entry: "_Member", helpers: list["_Member"]
) -> tuple[str, str, dict[str, list[int]]] | None:
    """Inline ``helpers``, naming a result whenever the inliner asks for it."""
    notes: dict[str, str] = {}
    blended: list[_Member] = []

    for helper in helpers:
        result = _blend(entry, helper)

        if result is None:
            return None

        entry, changed, name = result
        blended.append(changed)

        if name:
            notes[changed[1].name] = f"# inline: {changed[1].name} => {name}"

    while True:
        reference = _write_reference(entry, blended, list(notes.values()))

        try:
            return reference, *inline.inline(reference)
        except inline.Unsupported as error:
            nameless = _NAMELESS.match(str(error))

            if not nameless or nameless[1] in notes:
                return None

            name = nameless[1]
            short = re.sub(r"^_*(get_|is_)?", "", name) or "value"
            notes[name] = f"# inline: {name} => {short}"
        except (AssertionError, AttributeError, KeyError, TypeError, ValueError):
            # Printing some syntax loses details. Such a function is no use here.
            return None


def _find_helpers(
    entry: "_Member", functions: list["_Member"]
) -> list["_Member"]:
    """List the functions that ``entry`` calls and that could be expanded."""
    owner, function = entry
    calls = collections.Counter(map(inline.called_name, ast.walk(function)))
    names = collections.Counter(other.name for _, other in functions)

    return [
        (home, other)
        for home, other in functions
        if other is not function
        and calls[other.name] == 1
        and names[other.name] == 1
        and (home is owner or isinstance(home, ast.Module))
        and _count_lines(other) >= _FEWEST_HELPER_LINES
    ]


def _sample_module(job: tuple[str, pathlib.Path, frozenset[str]]) -> list[_Sample]:
    """Expand every function of one module, using each helper only once."""
    module, path, reserved = job

    try:
        functions = inline.list_functions(ast.parse(path.read_text(encoding="utf8")))
    except (SyntaxError, UnicodeDecodeError):
        return []

    samples = []
    used = set(reserved)
    functions = [pair for pair in functions if pair[1].name not in reserved]

    for entry in sorted(functions, key=lambda pair: -_count_lines(pair[1])):
        name = entry[1].name

        if name in used or len(_body(entry[1])) < _FEWEST_CALLER_STATEMENTS:
            continue

        kept: list[_Member] = []
        best = None

        for helper in _find_helpers(entry, functions):
            result = _expand(entry, [*kept, helper])

            if result:
                kept.append(helper)
                best = result

        if not best or len(best[1].splitlines()) > _MOST_LINES:
            continue

        reference, source, expected = best
        used.update([name, *(helper.name for _, helper in kept)])
        ranges = tuple(sorted((first, last) for first, last in expected.values()))
        samples.append(_Sample(f"{module}:{name}", module, source, reference, ranges))

    return samples


def _is_for_confirmation(module: str) -> bool:
    digest = hashlib.sha256(module.encode()).digest()

    return digest[0] < _CONFIRM_SHARE * 256


def _keep_new(samples: list[_Sample], seen: set[str]) -> list[_Sample]:
    """Keep the samples whose helpers have not been seen, and remember them."""
    kept = []

    for sample in samples:
        lines = textwrap.dedent(sample.source).splitlines()
        texts = {
            textwrap.dedent("\n".join(lines[start - 1 : end]))
            for start, end in sample.expected
        }

        if not texts & seen:
            kept.append(sample)

        seen |= texts

    return kept


def _drop_repeats(samples: list[_Sample]) -> list[_Sample]:
    """Keep one function per helper text.

    Some modules start dozens of functions with the same helper. Counting each
    of them would reward knowing that one helper.
    """
    seen: set[str] = set()
    kept = _keep_new(samples, seen)

    return kept


def _list_jobs(
    roots: list[pathlib.Path],
) -> list[tuple[str, pathlib.Path, frozenset[str]]]:
    """Name every module to sample below the roots."""
    reserved = _reserved_names()
    jobs = [
        (f"{root.resolve().name}/{relative}", path, reserved)
        for root in roots
        for path in sorted(root.rglob("*.py"))
        if not _IGNORED.search(relative := path.relative_to(root).as_posix())
    ]

    return jobs


def _collect(roots: list[pathlib.Path]) -> list[_Sample]:
    """Expand what can be expanded in every module below ``roots``."""
    jobs = _list_jobs(roots)

    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        found = pool.map(_sample_module, jobs, chunksize=8)

        return _drop_repeats([sample for samples in found for sample in samples])


def _write(samples: list[_Sample], folder: pathlib.Path) -> None:
    """Save the sources next to an index that holds the boundaries."""
    folder.mkdir(parents=True)
    index = []

    for number, sample in enumerate(samples):
        for suffix, text in (("source", sample.source), ("caller", sample.reference)):
            path = folder / f"{number:04}_{suffix}.py"
            path.write_text(text, encoding="utf8", newline="\n")

        index.append({"name": sample.name, "expected": sample.expected})

    (folder / "index.json").write_text(json.dumps(index, indent=1), encoding="utf8")
    print(f"{folder}: {len(samples)} functions")


def _parse_arguments() -> argparse.Namespace:
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("roots", nargs="+", type=pathlib.Path)
    parser.add_argument("--out", required=True, type=pathlib.Path)
    namespace = parser.parse_args()

    return namespace


def _write_halves(
    namespace: argparse.Namespace, samples: list[_Sample]
) -> None:
    """Split the samples into the tune and confirm sets."""
    for name, wanted in (("tune", False), ("confirm", True)):
        chosen = [one for one in samples if _is_for_confirmation(one.module) is wanted]
        _write(chosen, namespace.out / name)


def _write_splits(namespace: argparse.Namespace) -> None:
    """Collect the samples and write the tune and confirm sets."""
    samples = _collect(namespace.roots)

    _write_halves(namespace, samples)


def _main() -> None:
    """Build both halves in a fresh folder."""
    namespace = _parse_arguments()
    _write_splits(namespace)


if __name__ == "__main__":
    _main()
