def split_path_asunder(path, normalize=True):
    r"""Split a path up into individual folders.

    This function is OS-independent but does not take into account Windows
    drive letters. For that, check out split_os_path_asunder.

    Reference:
        http://www.stackoverflow.com/questions/4579908.

    Note:
        If this method is used on Windows paths, it's recommended to
        os.path.splitdrive() before running this method on some path, to
        handle edge cases where driver letters have different meanings
        (example: c:path versus c:\path)

    Args:
        path (str):
            The path to split up into parts.
        normalize (bool, optional):
            If True, `path` will be converted to the current OS's
            separators before attempting to split the path into chunks.
            This tends to lead to more accurate splits on Linux. If
            False, process the paths as-is. This is useful when you want
            to process a path that is coming from a different OS and
            have greater control over the split. Default is True.

    Returns:
        list[str]: The split path.

    """
    if not path:
        return []

    parts = []

    if normalize:
        path = os.path.normpath(path)

    while True:
        newpath, tail = os.path.split(path)

        if newpath == path:
            assert not tail

            if path:
                parts.append(path)

            break

        parts.append(tail)
        path = newpath
    parts.reverse()

    return parts
