"""Check every before and after pair in ``tests``, and the tool that writes them."""

import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest
import unittest.mock

import fixtures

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
    """Exactly the marked lines move, and wrong files are reported."""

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
        topic = self._write("movable", _SAFE)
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
        """Lines that cannot move alone are good, even if a larger range can move."""
        topic = self._write("good", _SHARED)
        (topic / "before.py").rename(topic.with_suffix(".py"))
        result = _run(str(topic.parents[1]))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_marks_stay_private(self) -> None:
        """No program ever gets a file that still has a mark."""
        folder = self._write("movable", _SAFE).parents[1].resolve()
        run = subprocess.check_output
        seen: list[str] = []

        def spy(
            command: tuple[str | pathlib.Path, ...],
            *,
            cwd: pathlib.Path | None = None,
            encoding: str | None = None,
        ) -> bytes | str:
            files = [
                pathlib.Path(item) for item in command if str(item).endswith(".py")
            ]
            seen.extend(item.read_text(encoding="utf-8") for item in files)

            return run(command, cwd=cwd, encoding=encoding)

        with unittest.mock.patch.object(subprocess, "check_output", spy):
            fixtures._load(folder)

        # One question is about suggestions and the other about the marked line.
        self.assertEqual(seen, [_SAFE.replace("  # split", "")] * 2)

    def test_badly_written_mark(self) -> None:
        """A mark that would reach wanna-split is an error."""
        topic = self._write("movable", _SAFE.replace("  # split", " # split"))
        result = _run(str(topic.parents[1]))
        self.assertIn("needs two spaces", result.stderr)

    def test_wrong_folder(self) -> None:
        """The tool names the right folder, but leaves the files where they are."""
        plain = _SAFE.replace("  # split", "")
        topic = self._write("bad", plain)
        result = _run(str(topic.parents[1]), "--update")
        self.assertIn("bad/topic/before.py belongs in good", result.stdout)
        self.assertEqual(result.returncode, 1)

        good = topic.parents[1] / "good"
        good.mkdir()
        (topic / "before.py").rename(good / "topic.py")
        self.assertEqual(_run(str(good.parent)).returncode, 0)
        (good / "topic.py").write_text(_SAFE, encoding="utf-8")
        result = _run(str(good.parent), "--update")
        self.assertIn("good/topic.py belongs in movable", result.stdout)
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
