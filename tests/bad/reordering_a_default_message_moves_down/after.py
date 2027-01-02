"""A default message moves down.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def check_release(tag, repository):
    summary = _lines_8_15(repository, tag)
    message = "nothing to release"

    if summary:
        repository.log(summary)
        if repository.is_signed(tag):
            message = f"{tag} is ready: {summary}"
        else:
            message = f"{tag} needs a signature"

    repository.log(message)
    return message


# WS201
def _lines_8_12(repository, tag):
    commit = repository.find(tag)
    parents = repository.parents(commit)
    changed = set()
    for parent in parents:
        changed.update(repository.diff(parent, commit))
    return changed


# WS201
# Line 14 moves below line 15, proven safe: it only stores a constant in `message`, which nothing it passes uses
def _lines_8_15(repository, tag):
    changed = _lines_8_12(repository, tag)
    areas = sorted({path.split("/")[0] for path in changed})
    summary = ", ".join(areas)
    return summary
