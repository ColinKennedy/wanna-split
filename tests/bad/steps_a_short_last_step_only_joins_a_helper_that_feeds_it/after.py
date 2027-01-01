"""A short last step only joins a helper that feeds it.

Copies of one operation, and neighbors that hand over a single value.

The ending now needs a second value, which the helper does not give.
"""


def get_repository_url(package):
    try:
        url = package.revision['push_url']
        if url:
            return url
    except KeyError:
        raise exceptions.InvalidPackage(package, finder.get_package_root(package), 'Package "{package}" has no repository URL.'.format(package=package))
    except (AttributeError, TypeError):
        pass
    repository = _lines_18_27(package)
    return _lines_28_33(repository)


# WS201
def _lines_18_27(package):
    path = finder.get_package_root(package)
    if not path:
        raise exceptions.InvalidPackage(package, path, 'no path on-disk.')
    try:
        repository = git.Repo(path, search_parent_directories=True)
    except exc.InvalidGitRepositoryError:
        try:
            repository = _guess_repository_from_symlinks(path)
        except (RuntimeError, exc.InvalidGitRepositoryError):
            raise exceptions.NoGitRepository(package, path, 'is not in a Git repository.')
    return repository


# WS205
def _lines_28_33(repository):
    remotes = repository.remotes
    try:
        origin = remotes.origin
    except AttributeError:
        raise exceptions.NoRepositoryRemote('No remote origin could be found for "{repository}".'.format(repository=repository))
    return list(origin.urls)[0]


# Was: return list(origin.urls)[0]
# Now: return choose(origin.urls, package)
def get_repository_url_2(package):
    try:
        url = package.revision['push_url']
        if url:
            return url
    except KeyError:
        raise exceptions.InvalidPackage(package, finder.get_package_root(package), 'Package "{package}" has no repository URL.'.format(package=package))
    except (AttributeError, TypeError):
        pass
    repository = _lines_47_56(package)
    remotes = repository.remotes
    try:
        origin = remotes.origin
    except AttributeError:
        raise exceptions.NoRepositoryRemote('No remote origin could be found for "{repository}".'.format(repository=repository))
    return choose(origin.urls, package)


# WS201
def _lines_47_56(package):
    path = finder.get_package_root(package)
    if not path:
        raise exceptions.InvalidPackage(package, path, 'no path on-disk.')
    try:
        repository = git.Repo(path, search_parent_directories=True)
    except exc.InvalidGitRepositoryError:
        try:
            repository = _guess_repository_from_symlinks(path)
        except (RuntimeError, exc.InvalidGitRepositoryError):
            raise exceptions.NoGitRepository(package, path, 'is not in a Git repository.')
    return repository
