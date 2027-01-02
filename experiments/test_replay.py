"""Check that the replay notices trouble, and that the repository's snippets have none.

Nothing here needs a download. The temporary folder is a suggestion written by
hand, so it does not matter whether wanna-split would make it.
"""

import ast
import collections
import itertools
import pathlib
import tempfile
import time
import types
import unittest

import extract
import replay
import routes
import sabotage
import workers
from extract import Operation

_CLI = ("cargo", "run", "--quiet", "-p", "wanna-split", "--")
_SAMPLE = 25

_REPORT = """\
def export_report(rows, publish, settings):
    if not rows:
        return 0

    holder = tempfile.TemporaryDirectory()
    root = holder.name
    title = settings.title.strip()
    slug = title.lower().replace(" ", "-")
    folder = os.path.join(root, slug)
    os.makedirs(folder)

    for number, row in enumerate(rows):
        write(os.path.join(folder, f"{number}.txt"), row)

    publish(folder)

    return len(rows)
"""
_ORDER = """\
def order(cart, prices, log):
    log("start")
    total = 0
    for item in cart:
        total = total + prices[item]
    log(total)
    tax = prices.tax(total)
    log(tax)
    return total + tax
"""
_WRITER = """\
def f(a):
    import pathlib
    b = pathlib.Path({path!r})
    b.write_text("made")
    with open({path!r}, "w") as file:
        file.write(a)
    return b
"""
# The line of the last statement is the interesting one.
_MOVE = """\
def f(a):
    c = a.c()
    b = 0
    d = c.d()
    return a.e(d, b)
"""
_BRANCHES = """\
def f(a):
    if a:
        return
    while a.b:
        if a.c:
            a.d()
        else:
            a.e()
"""
_FLAG = """\
def f(a):
    if a.c():
        if a.d():
            b = False
            if a.e:
                if a.g() is not None:
                    b = a.h in a.i
            if a.j():
                if b:
                    a.k()
"""
# What wanna-split says next to a range that needs more than a plain call.
_ADVICE = types.MappingProxyType(
    {
        "yield_from": (
            "def f(a):\n    a.b()\n    for x in a:\n        yield x\n    a.c()",
            Operation(3, 4, ("a",), (), (), "yield_from"),
        ),
        "assignment": (
            "def f(a, b):\n    c = a.d(b)\n    a[b] = c.e()\n    a.f()",
            Operation(2, 3, ("a", "b"), (), (), "assignment"),
        ),
        "fallback_none": (
            (
                "def f(a):\n    b = None\n    if a.c:\n        try:\n"
                "            b = a.d()\n        except OSError:\n"
                "            a.e()\n    return b"
            ),
            Operation(4, 7, ("a",), ("b",), (), "fallback_none"),
        ),
    }
)


class CompareTests(unittest.TestCase):
    """Compare a function with a split that somebody wrote by hand."""

    def test_good_range(self) -> None:
        """A correct split does the same things and keeps every statement."""
        rewrite = _rewrite(
            _ORDER, "order", Operation(3, 5, ("cart", "prices"), ("total",))
        )
        self.assertTrue(replay._is_in_place(rewrite))
        self.assertEqual(replay.compare(rewrite), replay.Verdict(replay.MATCHED))

    def test_hidden_folder(self) -> None:
        """The folder is gone before ``makedirs`` if only the helper holds it."""
        bad = Operation(5, 9, ("settings",), ("folder",))
        verdict = replay.compare(_rewrite(_REPORT, "export_report", bad))
        self.assertEqual(verdict.kind, replay.DIFFERENT)
        self.assertIn("cleans up", verdict.detail)

        good = bad._replace(outputs=("holder", "folder"))
        verdict = replay.compare(_rewrite(_REPORT, "export_report", good))
        self.assertEqual(verdict.kind, replay.MATCHED)

    def test_advice(self) -> None:
        """Carry out advice that a plain call would get wrong."""
        for name, (source, operation) in _ADVICE.items():
            with self.subTest(name):
                rewrite = _rewrite(source, "f", operation)
                self.assertTrue(replay._is_in_place(rewrite))
                self.assertEqual(replay.compare(rewrite).kind, replay.MATCHED)

        with self.assertRaises(extract.Unsupported):
            _rewrite(
                "def f(a, b):\n    c = a()\n    b.append(c)",
                "f",
                Operation(2, 3, ("a", "b"), ("c",), (), "caller_append"),
            )

    def test_code_that_does_not_run(self) -> None:
        """Nobody knows about a line that no run gets to, so it never passes."""
        source = "def f(a):\n    a.b()\n    for x in ():\n        a.c(x)\n    a.d()"
        verdict = replay.compare(_rewrite(source, "f", Operation(3, 4, ("a",), ())))
        self.assertEqual(verdict.kind, replay._PARTLY_RUN)
        self.assertIn("[4]", verdict.detail)

        source = "def f(a):\n    for x in ():\n        a.b(x)\n        a.c(x)"
        operation = Operation(3, 4, ("a", "x"), ())
        verdict = replay.compare(_rewrite(source, "f", operation))
        self.assertEqual(verdict.kind, replay._NEVER_RUN)

    def test_late_reset(self) -> None:
        """A flag that is reset too late only shows where somebody reads it."""
        rewrite = _rewrite(_FLAG, "f", Operation(4, 7, ("a",), ("b",)))
        self.assertEqual(replay.compare(rewrite).kind, replay.MATCHED)
        body = rewrite.helpers[0].body
        body[0], body[1] = body[1], body[0]
        self.assertEqual(replay.compare(rewrite).kind, replay.DIFFERENT)
        self.assertFalse(replay._is_in_place(rewrite))

    def test_endless_loop(self) -> None:
        """A loop that never ends is cut off, and that says nothing either."""
        source = "def f(a):\n    while True:\n        a = 1\n        b = a"
        verdict = replay.compare(_rewrite(source, "f", Operation(3, 4, (), ())))
        self.assertEqual(verdict.kind, replay._NEVER_RUN)

    def test_no_side_effects(self) -> None:
        """The code under test neither reads nor writes any real file."""
        folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        source = _WRITER.format(path=str(folder / "made.txt"))
        rewrite = _rewrite(source, "f", Operation(2, 7, ("a",), ()))
        self.assertEqual(replay.compare(rewrite).kind, replay.MATCHED)
        self.assertEqual(tuple(folder.iterdir()), ())


class MoveTests(unittest.TestCase):
    """Move one statement out of the way before the rest becomes a helper."""

    def _check(self, source: str, operation: Operation) -> replay._Report:
        folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        path = folder / "source.py"
        path.write_text(source, encoding="utf8")

        return replay._check(extract.Suggestion(path, "f", (operation,)))

    def test_proven(self) -> None:
        """A constant can go either way, and the split still matches."""
        for goes_before in (True, False):
            with self.subTest(goes_before=goes_before):
                report = self._check(_MOVE, _move(goes_before))
                self.assertEqual(replay._list_failures((report,)), ())
                self.assertEqual(report.in_place, 1)
                (move,) = report.moves
                self.assertTrue(move.is_alone)
                self.assertEqual(move.verdict.kind, replay.MATCHED)

    def test_wrong_promise(self) -> None:
        """A call is never proven, and the replay sees it move by itself."""
        source = _MOVE.replace("b = 0", "b = a.b()")
        report = self._check(source, _move(True))
        self.assertEqual(report.moves[0].verdict.kind, replay.DIFFERENT)
        text = "; ".join(replay._list_failures((report,)))
        self.assertIn("not proven safe", text)
        self.assertIn("move: ", text)

    def test_review(self) -> None:
        """The same move is no failure if wanna-split asks for a review."""
        source = _MOVE.replace("b = 0", "b = a.b()")
        report = self._check(source, _move(True, is_proven=False))
        self.assertEqual(report.moves[0].verdict.kind, replay.DIFFERENT)
        self.assertEqual(replay._list_failures((report,)), ())

    def test_dependency(self) -> None:
        """A statement never passes the one that it reads from."""
        source = _MOVE.replace("b = 0", "b = c")
        report = self._check(source, _move(True))
        self.assertIn("shares c", "; ".join(replay._list_failures((report,))))

    def test_inner_names(self) -> None:
        """A name of a nested scope is not shared, unless it comes from outside."""
        for passed, moved, expected in (
            ("a = [x for x in y]", "b = [x for x in z]", frozenset()),
            ("def g(b): return b", "b = 1", frozenset()),
            ("def g(): return b", "b = 1", frozenset("b")),
            ("a = [b for b in b]", "b = 1", frozenset("b")),
            ("a = [(b := x) for x in y]", "c = b", frozenset("b")),
        ):
            with self.subTest(passed):
                old, new = (
                    extract._find_visible(ast.parse(text).body)
                    for text in (passed, moved)
                )
                shared = (new[0] & old[1]) | (old[0] & new[1])
                self.assertEqual(shared, expected)

    def test_edge(self) -> None:
        """A gap at the edge of a range is no gap."""
        bad = _move(True)._replace(start=3)
        report = self._check(_MOVE, bad)
        self.assertIn("inside the range", "; ".join(report.problems))


class RouteTests(unittest.TestCase):
    """Find the way to a statement."""

    def test_nested(self) -> None:
        """Skip the early exit, enter both blocks and take the ``else``."""
        route = routes.find_route(ast.parse(_BRANCHES).body[0], (8, 12))
        self.assertEqual(route.answers, {(2, 4): False, (4, 4): True, (5, 8): False})
        self.assertFalse(route.needs_error)

    def test_handler(self) -> None:
        """Only an error leads into an ``except`` clause."""
        source = "def f(a):\n    try:\n        a()\n    except OSError:\n        a.b()"
        function = ast.parse(source).body[0]
        self.assertTrue(routes.find_route(function, (5, 8)).needs_error)
        self.assertEqual(routes.find_risky(function), {(3, 8)})


class SabotageTests(unittest.TestCase):
    """Break good splits and expect the replay to notice."""

    def test_harmless(self) -> None:
        """Only excuse a swap that cannot matter."""
        known = frozenset("abc")

        for text, expected in (
            ("a = []\nb = c", True),
            ("'text'\nf()", True),
            ("a = b\nb = 1", False),
            ("a = 1\nf(a)", False),
            ("a = f()\nb = g()", False),
            ("a = unknown\nf()", False),
        ):
            with self.subTest(text):
                first, second = ast.parse(text).body
                self.assertEqual(sabotage._is_harmless(first, second, known), expected)

    def test_each_kind(self) -> None:
        """Every kind of damage to one small function is noticed."""
        operation = Operation(3, 7, ("cart", "prices", "log"), ("total", "tax"))
        outcomes = {
            (damage.kind, sabotage._judge(damage))
            for damage in sabotage._damage(_ORDER, "order", operation)
        }
        self.assertEqual(outcomes, {(kind, "noticed") for kind in sabotage._KINDS})


class SnippetTests(unittest.TestCase):
    """Ask wanna-split about the examples of this repository."""

    def test_suggestions(self) -> None:
        """Every suggestion keeps the order, and no run tells the two apart."""
        samples = tuple(
            replay.draw(_CLI, source, 0) for source in replay._find_snippets()
        )
        reports = tuple(itertools.chain.from_iterable(replay._check_all(samples)))
        self.assertEqual(replay._list_failures(reports), ())
        ranges = sum(report.ranges for report in reports)
        kinds = collections.Counter(
            verdict.kind for report in reports for _, verdict in report.verdicts
        )
        self.assertGreater(ranges, 0)
        self.assertEqual(
            sum(report.in_place for report in reports) + kinds[replay._UNSUPPORTED],
            ranges,
        )
        self.assertGreater(kinds[replay.MATCHED] / ranges, 0.9)

    def test_reordering(self) -> None:
        """No run tells a move apart that wanna-split calls proven safe."""
        command = (*_CLI, "--allow-reordering")
        samples = tuple(
            replay.draw(command, source, 0) for source in replay._find_snippets()
        )
        reports = tuple(itertools.chain.from_iterable(replay._check_all(samples)))
        self.assertEqual(replay._list_failures(reports), ())

    def test_sabotage(self) -> None:
        """The same check notices almost all damage to the same suggestions."""
        suggestions = itertools.chain.from_iterable(
            replay.draw(_CLI, source, _SAMPLE).suggestions
            for source in replay._find_snippets()
        )
        counts = collections.Counter(
            (count.kind, count.outcome) for count in sabotage._measure(tuple(suggestions))
        )

        # A folder that disappears right before the function ends is no trouble.
        for kind, least in (
            ("swap", 0.9),
            ("move", 0.9),
            ("input", 0.95),
            ("output", 0.95),
            ("cleanup", 0.6),
        ):
            with self.subTest(kind):
                noticed, missed = counts[kind, "noticed"], counts[kind, "missed"]
                self.assertGreater(noticed, 0)
                self.assertGreater(noticed / (noticed + missed), least)


class WorkerTests(unittest.TestCase):
    """Stop a call that hangs."""

    def test_bad_items(self) -> None:
        """A slow item and an error each leave the other answers alone."""
        late, good, wrong = workers.run(_answer_slowly, (60.0, 0.0, -1.0), 5.0)
        self.assertEqual(late, workers.Answer(None, "no answer within 5 seconds"))
        self.assertEqual(good, workers.Answer(0.0))
        self.assertIn("ValueError", wrong.error)


def _rewrite(source: str, name: str, operation: Operation) -> extract.Rewrite:
    return extract.rewrite(source, name, (operation,))


def _move(goes_before: bool, *, is_proven: bool = True) -> Operation:
    """Suggest the two calls around the third line, which is in the way."""
    return Operation(
        2,
        4,
        ("a",),
        ("d",),
        reorder=extract.Reorder(3, 3, goes_before, is_proven),
    )


def _answer_slowly(seconds: float) -> float:
    if seconds < 0:
        raise ValueError(seconds)

    time.sleep(seconds)

    return seconds


if __name__ == "__main__":
    unittest.main()
