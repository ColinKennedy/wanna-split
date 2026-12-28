# rez_developer_packages 33d13d42 rez_utilities/python/rez_utilities/help_manager.py
def _discover_external_directory(excludes=frozenset()):
    """Find the first directory in the call stack which comes from outside of `excludes`.

    Args:
        excludes (set[str]):
            The absolute path to any directory which should be ignored
            while running this function. Default default, even if no
            paths are given, this module's current Rez package is always excluded.

    Raises:
        RuntimeError: If no external file path could be found or resolved.

    """
    file_path = _get_first_external_path(excludes=excludes)

    if not file_path:
        raise RuntimeError(
            "No directory was provided and the caller directory could not be found."
        )

    directory = os.path.dirname(file_path)

    if os.path.isdir(directory):
        return directory

    resolved = _resolve_rez_path(file_path)

    if not resolved:
        raise RuntimeError(
            'No directory was found. The found path "{file_path}" is not a valid file path. '
            'And no "real" path could be automatically found.'.format(
                file_path=file_path
            )
        )

    return os.path.dirname(resolved)


def _resolve_rez_path(path):
    """Find the first path in :attr:`sys.path` which represents some given `path`.

    Python .egg paths tend to be incomprehensible, like
    "build/some_rez_package/1.0.0/namespace/file.py". So this function's
    job is to find the "real", location of the egg where file.py came
    from. This function is only an approximation. After all, file.py
    isn't actually a literal file on disk. It's a resource, within a
    .egg file.

    This function assumes that the .egg comes from another Rez package.
    And installed Rez packages are always named after the Rez package
    family + version. So we split the path up and use that name +
    version pair to find the real .egg path.

    Args:
        path (str): Some raw stack line to the contents of a Python .egg file.

    Returns:
        str: The found real path, if any.

    """
    parts = pathrip.split_os_path_asunder(path)

    if not parts:
        return ""

    if parts[0] == "build":
        parts[:] = parts[1:]

    all_sys_parts = [
        (sys_path, pathrip.split_os_path_asunder(sys_path)) for sys_path in sys.path
    ]

    for name, version in iterbot.make_chains(parts):
        for sys_path, sys_parts in all_sys_parts:
            try:
                next(iterbot.iter_sub_finder([name, version], sys_parts))
            except StopIteration:
                # Nothing was found. Just ignore the path.
                continue

            return sys_path

    return ""
