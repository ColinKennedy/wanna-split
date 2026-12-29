"""Exercise the same version check as a PR, including Git's base tree lookup."""

import pathlib
import subprocess
import sys
import tempfile
import unittest

_CHECK = pathlib.Path(__file__).resolve().with_name("check_version.py")


class VersionTests(unittest.TestCase):
    """The version check against real Git trees."""
    def setUp(self) -> None:
        """Start an empty repository that has a place for the manifest."""
        self.root = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.manifest = self.root / "wanna-split" / "Cargo.toml"
        self.manifest.parent.mkdir()
        self._git("init", "--quiet")

    def _git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", *args], cwd=self.root, encoding="utf-8"
        ).strip()

    def _write(self, version: str) -> None:
        self.manifest.write_text(
            f'[package]\nname = "wanna-split"\nversion = "{version}"\n',
            encoding="utf-8",
            newline="\n",
        )

    def _base(self, version: str) -> str:
        self._write(version)
        self._git("add", "wanna-split")

        return self._git("write-tree")

    def _check(self, base: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(_CHECK), base],
            cwd=self.root,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )

    def test_larger_patch_minor_and_major_versions_pass(self) -> None:
        """Accept a higher patch, minor or major number."""
        base = self._base("1.9.9")

        for version in ("1.9.10", "1.10.0", "2.0.0"):
            with self.subTest(version=version):
                self._write(version)
                result = self._check(base)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), version)

    def test_unchanged_and_lower_versions_fail(self) -> None:
        """Reject a version that does not go up."""
        base = self._base("1.10.0")

        for version in ("1.10.0", "1.9.99", "0.20.0"):
            with self.subTest(version=version):
                self._write(version)
                result = self._check(base)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("above 1.10.0", result.stderr)

    def test_initial_package_is_allowed_only_with_a_real_base(self) -> None:
        """Allow the first release, but not an unknown base revision."""
        (self.root / "README.md").touch()
        self._git("add", "README.md")
        base = self._git("write-tree")
        self._write("0.1.0")
        self.assertEqual(self._check(base).returncode, 0)
        self.assertNotEqual(self._check("unknown-ref").returncode, 0)

    def test_missing_or_invalid_cli_versions_fail(self) -> None:
        """Reject a missing manifest and malformed versions."""
        base = self._base("0.1.0")
        self.manifest.unlink()
        self.assertNotEqual(self._check(base).returncode, 0)

        for version in ("0.2", "1.0.01", "1.0.0+local", "nope"):
            with self.subTest(version=version):
                self._write(version)
                self.assertNotEqual(self._check(base).returncode, 0)


if __name__ == "__main__":
    unittest.main()
