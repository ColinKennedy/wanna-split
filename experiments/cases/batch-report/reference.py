# rez_developer_packages 33d13d42 rez_batch_process/python/rez_batch_process/cli.py
# inline: __gather_package_data.packages -> candidates
# inline: _print_ignored.packages -> ignored_packages
def __report(arguments, _):
    """Print out every package and its status information.

    This function prints out

    - Packages that were found as "invalid"
    - Packages that were skipped automatically
    - Packages that were ignored explicitly (by the user)

    Args:
        arguments (:class:`argparse.Namespace`):
            The base user-provided arguments from command-line.
        _ (:class:`argparse.Namespace`):
            An un-used argument for this function.

    """
    ignored_packages, other_packages, invalid_packages, skips = __gather_package_data(
        arguments
    )

    packages, invalids = worker.report(
        other_packages,
        maximum_repositories=arguments.maximum_repositories,
        maximum_rez_packages=arguments.maximum_rez_packages,
    )

    invalids.extend(invalid_packages)

    _print_ignored(ignored_packages)
    print("\n")
    _print_skips(skips, arguments.verbose)
    print("\n")
    _print_invalids(invalids, arguments.verbose)
    print("\n")
    _print_missing(packages, arguments.verbose)

    sys.exit(0)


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


def _print_ignored(packages):
    """Print every package as "ignored".

    Args:
        packages (iter[:class:`rez.packages_.Package`, str]):
            The Rez package and the glob pattern that it matched against.

    """
    if not packages:
        print("## No Rez package was set to be ignored")
        print("No data found")

        return

    print("## Every package in this list was explicitly set to ignored by the user")

    for package, pattern in sorted(packages, key=_get_package_name):
        print(
            'Package: {package.name} - Pattern: "{pattern}"'.format(
                package=package, pattern=pattern
            )
        )


def _print_skips(skips, verbose):
    """Print the Rez packages that were skipped automatically by this tool.

    Skipped packages differ from "invalid" packages in that they are
    "valid Rez packages but just don't need the command run on". Ignored
    packages are Rez packages that the user explicitly said to not
    process. Skipped packages are packages that the user may have meant
    to process but this tool could not (for some reason or another).

    Args:
        skips (:attr:`.Skip`): A collection of Rez package, path on-disk, and a
            message the explains a reason for the skip.
        verbose (bool): If True, print out as much information as possible.
            If False, print out concise "one-liner" information.

    """
    if not skips:
        print("## No packages were skipped")
        print("Every found Rez package can be processed by the command.")

        return

    print("## Packages were skipped from running a command. Here's the full list:")

    template = "{issue.package.name}: {issue.reason}"

    if verbose:
        template = "{issue.package.name}: {issue.path}: {issue.reason}"

    for issue in skips:
        print(template.format(issue=issue))


def _print_invalids(invalids, verbose):
    """Print out the errors that were found.

    Args:
        invalids (iter[:class:`.CoreException`]): The exceptions that were
            raised while searching for packages. Each error contains the
            package, path on-disk to that package, and error message
            that was found.
        verbose (bool): If True, print out as much information as possible.
            If False, print out concise "one-liner" information.

    """
    if not invalids:
        print("## No Rez package was set as invalid.")
        print("Nothing is invalid. Which is a good thing!")

        return

    print("## Some packages were marked as invalid. Here's why:")

    template = "{package.name}: {message}"

    if verbose:
        template = "{package.name}: {path} {message}: {full}"

    for message in sorted(
        (
            template.format(
                package=error.get_package(),
                path=error.get_path(),
                message=str(error),
                full=error.get_full_message(),
            )
            for error in invalids
        )
    ):
        print(message)


def _print_missing(packages, verbose):
    """Print all Rez packages that should be run on.

    Args:
        packages (iter[:class:`rez.packages`]): The Rez packages that
            describe a Python module / package.
        verbose (bool): If True, print out as much information as possible.
            If False, print out concise "one-liner" information.

    """
    if not packages:
        print("## No Rez packages were found.")
        print("No data found")

        return

    print("## Your command affects these Rez packages.")

    template = "{package.name}"

    if verbose:
        template = "{package.name}: {path}"

    for line in sorted(
        template.format(package=package, path=finder.get_package_root(package))
        for package in packages
    ):
        print(line)
