"""Check which pushes to master get a release, with GitHub's answers made up."""

import contextlib
import io
import json
import pathlib
import runpy
import unittest
from unittest import mock

_SCRIPT = pathlib.Path(__file__).resolve().with_name("find_release.py")
_HERE = "owner/project"
_BOTTOM = ("bottom", "master", _HERE)
_MIDDLE = ("middle", "bottom", _HERE)
_TOP = ("top", "middle", _HERE)


class ReleaseTests(unittest.TestCase):
    """Pushes that differ in how the last commit got to master."""

    def test_a_pull_request_gets_a_release(self) -> None:
        """Accept a pull request into master."""
        self.assertEqual(_find(_BOTTOM), "true")

    def test_a_whole_stack_gets_a_release(self) -> None:
        """Accept the top of a stack that merged at once."""
        self.assertEqual(_find(_BOTTOM, _MIDDLE, _TOP), "true")

    def test_a_direct_push_gets_none(self) -> None:
        """Reject a last commit without a pull request, whatever came before."""
        self.assertEqual(_find(None), "false")
        self.assertEqual(_find(_BOTTOM, None), "false")

    def test_a_stack_has_to_reach_master(self) -> None:
        """Reject pull requests that only merged into another branch."""
        self.assertEqual(_find(_TOP), "false")
        self.assertEqual(_find(_BOTTOM, _TOP), "false")
        self.assertEqual(_find(("a", "b", _HERE), ("b", "a", _HERE)), "false")

    def test_a_fork_cannot_take_the_place_of_a_branch(self) -> None:
        """Reject a stack whose lower part is a fork's branch of the same name."""
        fork = ("bottom", "master", "stranger/project")
        self.assertEqual(_find(fork, _MIDDLE), "false")


def _describe(commit: str, pull: tuple[str, str, str]) -> str:
    """Write a pull request like GitHub's answer."""
    source, target, repository = pull

    return json.dumps(
        {"commit": commit, "source": f"{repository}:{source}", "target": target}
    )


def _find(*pushed: tuple[str, str, str] | None) -> str:
    """Push one commit for each pull request, or for None without one."""
    commits = tuple(f"commit-{index}" for index in range(len(pushed)))
    answers = {f"repos/{_HERE}/compare/old...{commits[-1]}": "\n".join(commits)}
    answers |= {
        f"repos/{_HERE}/commits/{commit}/pulls": _describe(commit, pull) if pull else ""
        for commit, pull in zip(commits, pushed, strict=True)
    }
    arguments = [str(_SCRIPT), _HERE, "old", commits[-1]]

    with (
        mock.patch(
            "subprocess.check_output", lambda command, **_: answers[command[2]]
        ),
        mock.patch("sys.argv", arguments),
        contextlib.redirect_stdout(io.StringIO()) as output,
    ):
        runpy.run_path(str(_SCRIPT), run_name="__main__")

    return output.getvalue().strip()


if __name__ == "__main__":
    unittest.main()
