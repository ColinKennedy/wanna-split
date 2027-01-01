"""Check every before and after pair in ``tests``, and the tool that writes them."""

import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest

_TOOL = pathlib.Path(__file__).with_name("fixtures.py")

_SAFE = textwrap.dedent(
    """\
    def show(item, emit):
        raw = item.code
        label = raw.strip()  # split
        return emit(label)
    """
)


_SHARED = textwrap.dedent(
    """\
    def show(item, emit):
        label = item.code
        read = lambda: label  # split
        label = item.name
        return emit(read, label)
    """
)


class FixtureTests(unittest.TestCase):
    """What wanna-split suggests has to match the files that people read."""

    def test_files_are_up_to_date(self) -> None:
        """Every topic shows the current suggestions, in the right folder."""
        result = _run()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("\n0 topics", f"\n{result.stdout}")


class ToolTests(unittest.TestCase):
    """The smallest range around a mark moves, and wrong files are reported."""

    def _write(self, kind: str, source: str) -> pathlib.Path:
        """Make a folder with one example that has no ``after.py`` yet."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        topic = pathlib.Path(folder.name, kind, "topic")
        topic.mkdir(parents=True)
        (topic / "before.py").write_text(source, encoding="utf-8")

        return topic

    def test_marked_line(self) -> None:
        """A helper follows its caller and keeps the comment."""
        topic = self._write("bad", _SAFE)
        root = str(topic.parents[1])
        self.assertIn("out of date", _run(root).stdout)
        self.assertEqual(_run(root, "--update").returncode, 0)
        expected = textwrap.dedent(
            """\
            def show(item, emit):
                raw = item.code
                label = _lines_3_3(raw)
                return emit(label)


            def _lines_3_3(raw):
                label = raw.strip()  # split
                return label
            """
        )
        self.assertEqual((topic / "after.py").read_text(encoding="utf-8"), expected)

    def test_marked_line_that_needs_others(self) -> None:
        """Lines that cannot move alone show what has to come along."""
        topic = self._write("bad", _SHARED)
        self.assertEqual(_run(str(topic.parents[1]), "--update").returncode, 0)
        after = (topic / "after.py").read_text(encoding="utf-8")
        self.assertIn("read = lambda: label  # split\n    label = item.name", after)
        self.assertIn("def _lines_3_4(", after)

    def test_wrong_folder(self) -> None:
        """A split in ``good`` and a missing one in ``bad`` are both mistakes."""
        plain = _SAFE.replace("  # split", "")
        topic = self._write("bad", plain)
        result = _run(str(topic.parents[1]), "--update")
        self.assertIn("bad/topic/before.py has nothing to split", result.stdout)
        self.assertEqual(result.returncode, 1)

        good = topic.parents[1] / "good"
        good.mkdir()
        (topic / "before.py").rename(good / "topic.py")
        self.assertEqual(_run(str(good.parent)).returncode, 0)
        (good / "topic.py").write_text(_SAFE, encoding="utf-8")
        result = _run(str(good.parent), "--update")
        self.assertIn("good/topic.py has something to split", result.stdout)
        self.assertEqual([item.name for item in good.iterdir()], ["topic.py"])


def _run(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        (sys.executable, "-B", _TOOL, *arguments),
        capture_output=True,
        check=False,
        encoding="utf-8",
    )


if __name__ == "__main__":
    unittest.main()
