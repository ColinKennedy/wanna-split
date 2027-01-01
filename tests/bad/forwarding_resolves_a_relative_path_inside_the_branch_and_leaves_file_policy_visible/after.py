"""Resolves a relative path inside the branch and leaves file policy visible.

Identify validation that belongs to a computed result, even without a private
local.
"""


def expand_paths(path, fallback=""):
    """Find every Python file in `path`.

    Args:
        path (str):
            An absolute or relative path to a Python file or folder on-disk.
        fallback (str, optional):
            A directory on-disk used to resolve `path`, if `path` is
            relative. This path must exist. Default: "".

    Raises:
        ValueError:
            If `path` is not a valid file or folder on-disk or if
            `fallback` is not provided but `path` is relative.

    Returns:
        set[str]: The found Python files.

    """
    if not os.path.isabs(path):
        path = _lines_28_40(fallback, path)

    if not os.path.exists(path):
        raise ValueError('Path "{path}" is not a file or folder.'.format(path=path))

    if os.path.isfile(path):
        return {path}

    output = _lines_48_53(path)

    return output


# WS203
def _lines_28_40(fallback, path):
    if not fallback:
        raise ValueError(
            'Path "{path}" cannot be relative if no fallback is given.'.format(
                path=path
            )
        )

    if not os.path.isdir(fallback):
        raise ValueError(
            'Text "{fallback}" is not a directory.'.format(fallback=fallback)
        )

    path = os.path.normpath(os.path.join(fallback, path))
    return path


# WS201
def _lines_48_53(path):
    output = set()

    for root, _, files in os.walk(path):
        for path_ in files:
            if path_.endswith(".py"):
                output.add(os.path.join(root, path_))
    return output
