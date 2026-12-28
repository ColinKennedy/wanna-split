# rez_developer_packages 33d13d42 rez_batch_process/python/rez_batch_process/cli.py
# inline: _split_the_ignored_packages.packages -> found_packages
# inline: _split_the_ignored_packages.package -> found_package
def __gather_package_data(arguments):
    """Use the user-provided CLI arguments to find Rez packages.

    Args:
        arguments (:class:`argparse.ArgumentParser`):
            The packages to ignore, paths to search for packages,
            the command to use for searching, and other important
            searching-related details.

    Returns:
        All of the data needed for the `__report` and `__run` functions.

    """
    ignore_patterns, packages_path, search_packages_path = _resolve_arguments(
        arguments.ignore_patterns,
        arguments.packages_path,
        arguments.search_packages_path,
    )
    rez_packages = set(arguments.rez_packages)

    package_finder = registry.get_package_finder(arguments.command)

    found_packages = []
    packages, invalid_packages, skips = package_finder(
        paths=packages_path + search_packages_path
    )

    for package in packages:
        if rez_packages and package.name not in rez_packages:
            skips.append(package)
        else:
            found_packages.append(package)

    ignored_packages, other_packages = _split_the_ignored_packages(
        found_packages, ignore_patterns
    )

    other_packages = sorted(other_packages, key=operator.attrgetter("name"))

    return ignored_packages, other_packages, invalid_packages, skips


def _resolve_arguments(patterns, packages_path, search_packages_path):
    """Convert user-provided data into glob expressions.

    Args:
        patterns (iter[str]):
            The strings to resolve into glob patterns. These strings
            could be glob expressions by themselves or they could
            be paths to files on-disk that contain glob expressions
            (one-expression-by-line).
        packages_path (str or list[str]):
            The Rez package directories that "run" or "report" will run
            on. It could be a path-separated string like "/foo:/bar" or
            a list of strings, like ["/foo", "/bar"].
        search_packages_path (str or list[str]):
            Extra Rez package directories that will be used to help
            resolve packages found in `packages_path`. The Rez packages
            found here will not be processed using "run" or "report".

    Returns:
        tuple[set[str], list[str]]:
            The resolved glob expressions and the paths to search for
            Rez packages.

    """

    def _read_patterns(path):
        try:
            with open(path, "r") as handler:
                return set(handler.read().splitlines())
        except IOError:
            return set()

    ignore_patterns = set()

    for item in patterns:
        if os.path.isfile(item) or os.path.isabs(item):
            # This happens in 2 scenarios
            # 1. The user-given pattern is actually a path on-disk
            # 2. The user does bash process substitution (e.g.
            #    `rez-batch-process report --ignore-patterns <(cat patterns.txt)`)
            #
            ignore_patterns.update(_read_patterns(item))
        else:
            ignore_patterns.add(item)

    if isinstance(packages_path, six.string_types):
        packages_path = packages_path.split(os.pathsep)

    if isinstance(search_packages_path, six.string_types):
        search_packages_path = search_packages_path.split(os.pathsep)

    return ignore_patterns, packages_path, search_packages_path


def _split_the_ignored_packages(packages, patterns):
    """Get the "user-ignored" Rez packages.

    Args:
        packages (iter[:class:`rez.packages_.Package`]):
            The Rez packages that may or may not need to be ignored.
        patterns (list[str]):
            All glob patterns that are used to find packages to ignore.
            If a Rez package's name matches even one of the strings in
            `patterns` then the package is ignored.

    Returns:
        tuple[set[:class:`rez.packages_.Package`], set[:class:`rez.packages_.Package`]]:
            The Rez packages to ignore, followed by the Rez packages to
            not ignore.

    """
    ignored = set()
    non_ignored = set()

    for package in packages:
        for pattern in patterns:
            if fnmatch.fnmatch(package.name, pattern):
                ignored.add((package, pattern))

                break
        else:
            non_ignored.add(package)

    return ignored, non_ignored
