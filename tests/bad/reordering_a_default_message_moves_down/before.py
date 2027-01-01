"""A default message moves down.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def check_release(tag, repository):
    commit = repository.find(tag)
    parents = repository.parents(commit)
    changed = set()
    for parent in parents:
        changed.update(repository.diff(parent, commit))
    areas = sorted({path.split("/")[0] for path in changed})
    message = "nothing to release"
    summary = ", ".join(areas)

    if summary:
        repository.log(summary)
        if repository.is_signed(tag):
            message = f"{tag} is ready: {summary}"
        else:
            message = f"{tag} needs a signature"

    repository.log(message)
    return message
