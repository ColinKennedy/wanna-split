def _guess_repository_from_symlinks(directory):
    """Find a built Rez package's repository by tracing through its symlinks.

    Rez packages are frequently built using symlinks when users are
    working locally. It's not "standard-practice" for Rez work but it's
    a very common one. So, if the package is built but not released
    and no repository can be found, try to use symlinks to "find" a
    repository for that package.

    Args:
        directory (str):
            The folder to search for symlinked Rez/repositories, recursively.

    Raises:
        RuntimeError:
            If no symlinks were found or multiple Rez packages were found through symlinks.

    Returns:
        :class:`git.Repo`: The found repository.

    """
    symlinks = set()

    for root, folders, files in os.walk(directory):
        for path in folders + files:
            full = os.path.join(root, path)

            if os.path.islink(full):
                symlinks.add(full)

    if not symlinks:
        message = 'Directory "{directory}" has no symlinks.'.format(directory=directory)
        _LOGGER.debug(message)

        raise RuntimeError(message)

    packages = {finder.get_nearest_rez_package(path).name for path in symlinks}

    if len(packages) != 1:
        raise RuntimeError(
            'More than one Rez package "{packages}" was found.'
            "".format(packages=packages)
        )

    path = next(iter(symlinks))
    real_path = os.path.realpath(os.readlink(path))

    return git.Repo(real_path, search_parent_directories=True)
