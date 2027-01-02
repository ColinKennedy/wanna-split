"""Print whether a push to master is the result of merging pull requests.

GitHub can merge a whole stack at once. Only the lowest pull request of a stack
targets master, and each of the others targets the one below it. Follow them down
from the last commit, so a stack gets a release just like a single pull request.
A direct push gets none.
"""

import argparse
import collections.abc
import dataclasses
import json
import subprocess

_TRUNK = "master"


@dataclasses.dataclass(frozen=True)
class _Merge:
    """A merged pull request and the commit that it became."""

    commit: str
    source: str
    target: str


def _ask(path: str, query: str) -> tuple[str, ...]:
    """Get the lines that a jq query finds in an answer of GitHub's API."""
    command = ("gh", "api", path, "--jq", query)

    return tuple(subprocess.check_output(command, encoding="utf-8").splitlines())


def _find_merges(repository: str, commit: str) -> tuple[_Merge, ...]:
    """Find the pull requests that became this very commit.

    The branch of a fork can have any name, such as the name of a branch in here.
    Add the repository to it, so nobody takes one for the other.
    """
    query = (
        ".[] | select(.merged_at) | {commit: .merge_commit_sha, target: .base.ref, "
        'source: "\\(.head.repo.full_name):\\(.head.ref)"}'
    )
    answers = _ask(f"repos/{repository}/commits/{commit}/pulls", query)
    merges = (_Merge(**json.loads(answer)) for answer in answers)

    return tuple(merge for merge in merges if merge.commit == commit)


def _reaches_trunk(
    repository: str, commit: str, merges: collections.abc.Iterable[_Merge]
) -> bool:
    """Follow the pull requests of a push from its last commit down to master."""
    left = frozenset(merges)
    found = frozenset(merge for merge in left if merge.commit == commit)

    while found:
        if any(merge.target == _TRUNK for merge in found):
            return True

        left -= found
        targets = frozenset(f"{repository}:{merge.target}" for merge in found)
        found = frozenset(merge for merge in left if merge.source in targets)

    return False


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", help="The owner and name, as in owner/name.")
    parser.add_argument("before", help="The last commit of master before the push.")
    parser.add_argument("after", help="The last commit of master after the push.")

    return parser.parse_args()


def _main() -> None:
    """Look at every commit of the push, and nothing older."""
    args = _parse_arguments()
    commits = _ask(
        f"repos/{args.repository}/compare/{args.before}...{args.after}",
        ".commits[].sha",
    )
    merges = tuple(
        merge for commit in commits for merge in _find_merges(args.repository, commit)
    )
    print(str(_reaches_trunk(args.repository, args.after, merges)).lower())


if __name__ == "__main__":
    _main()
