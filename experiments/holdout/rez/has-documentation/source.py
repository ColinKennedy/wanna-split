def has_documentation(package):
    """Check if the given Rez package has documentation already.

    The logic for this function is bit involved.

    There are 2 "categories" of Rez packages

    - source Rez packages (packages that haven't been built/installed/released yet).
    - built/installed/released packages.

    Built Rez packages may not actually have documentation installed
    with the package. So if documentation is missing, you have to
    check the repository that the package came from to be totally
    sure. You can clone the repository and check it locally or check
    the repository remotely (doing it remotely is much faster but is
    also more complex).

    Source Rez packages however contain 100% of the package
    definition plus its documentation configuration files. So
    we only need to query for files on-disk to figure out if
    documentation is missing this function is given a source Rez
    package.

    Args:
        package (:class:`rez.packages_.Package`):
            The Rez package to check for existing documentation.

    Raises:
        :class:`exceptions.NoGitRepository`:
            If a repository URL was found but the remote repository
            could not be reached.

    Returns:
        str: A generic message saying that the package already has documentation.

    """
    if not inspection.is_built_package(package):
        root = finder.get_package_root(package)

        if conf_manager.get_conf_file(root):
            return True

    repository = rez_git.get_repository_url(package)

    if not repository:
        raise exceptions.NoGitRepository(
            package,
            finder.get_package_root(package),
            "A built Rez package was found but it has no git repository.",
        )

    keep = _is_keep_temporary_files_enabled()
    directory = _get_temporary_directory()

    remote_file = git_link.has_package_conf(
        repository, package.name, directory=directory, keep=keep
    )

    if remote_file:
        return True

    return False
