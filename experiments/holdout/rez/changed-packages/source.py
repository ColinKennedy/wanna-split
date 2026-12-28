def _get_packages_which_must_be_changed(paths=None):
    """Get every Rez package that has imports to replace.

    Args:
        paths (list[str], optional):
            The directories to search for Rez package families,
            Default: :attr:`rez.config.config.packages_path`.

    Returns:
        tuple[:class:`rez.packages_.Package`, list, list]:
            All of the found Rez packages and a list of any Rez package
            that was considered invalid or any Rez packages that were
            valid but must be skipped, for some reason.

    """
    packages, invalids, skips = conditional.get_default_latest_packages(paths=paths)
    user_provided_namespaces = _get_user_provided_namespaces()
    expected_existing_namespaces = {old for old, _ in user_provided_namespaces}
    output = []

    for package in packages:
        if not repository_area.is_definition(package, serialise.FileFormat.py):
            skips.append(
                worker.Skip(
                    package,
                    finder.get_package_root(package),
                    "does not define a package.py file.",
                )
            )

            continue

        if not _needs_replacement(package, expected_existing_namespaces):
            skips.append(
                worker.Skip(
                    package,
                    finder.get_package_root(package),
                    "No namespaces need to be replaced.",
                )
            )

            continue

        output.append(package)

    return output, invalids, skips
