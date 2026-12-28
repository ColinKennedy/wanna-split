# rez_developer_packages 33d13d42 rez_utilities/python/rez_utilities/help_manager.py
# inline: get_nearest_external_rez_package.directory -> caller_directory
def get_data(  # pylint: disable=too-complex,missing-param-doc,missing-type-doc
    directory="",
    matches="",
    resolve=True,
    excludes=frozenset(),
):
    """Get a Rez package's help information.

    Args:
        directory (str, optional): The absolute path on-disk where
            a Rez package is assumed to be in. If no folder is given,
            this function will automatically find the Rez package which
            called this function and use that directory, instead.
        matches (str or callable[str] -> bool, optional): If nothing is given,
            the whole `help` attribute is returned. If a string is
            given, it matches the string against each key as a glob
            expression. Matches are returned. If a function is given,
            all True return values are shown and False are not. Default: "".
        resolve (bool, optional): If True and a `help` value is pointing
            to a relative path on-disk, that path is expanded into an
            absolute path and returned. If False, the path is returned
            as-is without being modified. Default is True.
        excludes (set[str]): The absolute path to any directory which
            should be ignored while running this function. Default
            default, even if no paths are given, this module's current
            Rez package is always excluded.

    Raises:
        ValueError: If no `directory` is given and one couldn't be automatically found.
        RuntimeError: If the `directory` has no Rez package inside of it.

    Returns:
        list[list[str, str]]: Each found package help key and value, if any.

    """

    def _check_directory(directory):
        """Check to make sure `directory` exists."""
        if directory and os.path.isdir(directory):
            raise ValueError(
                'Directory "{directory}" is not a Rez package.'.format(
                    directory=directory
                )
            )

        if directory:
            raise RuntimeError(
                'Directory "{directory}" does not exist and could not get a Rez package.'.format(
                    directory=directory
                )
            )

        raise ValueError(
            "No directory was given and no automatic Rez package could be found."
        )

    matches = _resolve_matches(matches)

    if not directory:
        package = get_nearest_external_rez_package(excludes=excludes)
    else:
        package = finder.get_nearest_rez_package(directory)

    _LOGGER.debug('Found package "%s".', package)

    if not package:
        _check_directory(directory)

    if not package.help:
        return []

    package_directory = os.path.dirname(package.filepath)

    if isinstance(package.help, six.string_types):
        help_ = [[rez_configuration.DEFAULT_HELP_LABEL, package.help]]
    else:
        help_ = package.help or []

    output = []

    for key, path in help_:
        if not matches(key):
            continue

        path_ = path

        if resolve:
            # Rez package `help` attributes are usually relative paths
            # or website URLs. If it's a file path, we need to make it
            # absolute again.
            #
            resolved_path = os.path.normcase(os.path.join(package_directory, path))

            if os.path.exists(resolved_path):
                path_ = resolved_path

        output.append([key, path_])

    return output


def _resolve_matches(matches):
    """Convert `matches` into a callable function for :func:`get_data` to use.

    Args:
        matches (str or callable[str] -> bool):
            If an empty string is given, a function which always return
            True is returned. If a non-empty string is given, a function
            which uses a glob expression is returned. And if `matches`
            is already a function, it's returned.

    Returns:
        callable[str] -> bool: The given `matches` or an auto-generated function.

    """

    def _return_true(_):
        return True

    def _matches(text, pattern):
        return text.startswith(pattern) or fnmatch.fnmatch(text, pattern)

    if not matches:
        return _return_true

    if isinstance(matches, six.string_types):
        return functools.partial(_matches, pattern=matches)

    return matches


def get_nearest_external_rez_package(excludes=frozenset()):
    """Find the first directory in the call stack which comes from outside of `excludes`.

    Args:
        excludes (set[str]):
            The absolute path to any directory which should be ignored
            while running this function. Default default, even if no
            paths are given, this module's current Rez package is always excluded.

    Raises:
        ValueError: If not directory was found.
        RuntimeError: If no external file path could be found or resolved.

    """
    directory = _discover_external_directory(excludes=excludes)

    if not os.path.isdir(directory):
        raise ValueError(
            'Text "{directory}" is not a directory.'.format(directory=directory)
        )

    _LOGGER.debug('Directory "%s" was found.', directory)
    package = finder.get_nearest_rez_package(directory)

    if not package:
        raise RuntimeError(
            'Directory "{directory}" is not in a Rez package.'.format(
                directory=directory
            )
        )

    return package
