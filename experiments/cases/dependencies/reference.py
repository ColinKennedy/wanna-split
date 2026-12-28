# rez_developer_packages 33d13d42 rez_python_compatibility/python/python_compatibility/dependency_analyzer.py
# inline: get_imported_namespaces.directory -> root
def get_dependency_paths(directories):
    """Find the dependencies of every Python file in `directories`.

    Args:
        directories (list[str]):
            The folders on-disk that may have Python files (with
            dependencies) to search through.

    Raises:
        NotImplementedError: If any path in `directories` doesn't exist.

    Returns:
        set[str]: The file paths on-disk where the namespaces point to.

    """
    missing = set()

    for directory in directories:
        if not os.path.isdir(directory):
            missing.add(directory)

    if missing:
        raise NotImplementedError(
            'Paths "{missing}" are not valid directories.'.format(missing=missing)
        )

    namespaces = get_imported_namespaces(directories)

    return _get_source_paths(namespaces)


def get_imported_namespaces(directories, convert_relative_imports=True):
    """Get every Python namespace dependency for every Python file in a set of folders.

    Args:
        directories (iter[str]):
            The absolute paths to folders on-disk that contain Python
            files. These Python files will be directly imported and
            parsed for either namespace imports and returned.
        convert_relative_imports (bool, optional):
            If True, force relative paths into absolute paths and
            return those "resolved" namespaces as part of the output.
            Otherwise, don't return any relative import namespaces.
            Default is True.

    Returns:
        set[:class:`python_compatibility.import_parser.Module`]:
            The dot-separated listing of every imported item.

    """
    namespaces = set()
    names = set()

    for directory in directories:
        for path in packaging.iter_python_files(directory):
            try:
                namespaces = import_parser.get_namespaces_from_file(
                    path,
                    absolute=convert_relative_imports,
                )
            except SyntaxError:
                _LOGGER.exception('Could not load "%s" due to a syntax error', path)

                continue

            for namespace in namespaces:
                namespace_text = namespace.get_namespace()

                if not convert_relative_imports and namespace_text.startswith("."):
                    continue

                if namespace_text not in names:
                    names.add(namespace_text)
                    namespaces.add(namespace)

    return namespaces


def _get_source_paths(namespaces):
    """Find the paths on-disk to every given Python dot-separated string.

    Warning:
        If any namespace in `namespaces` is not importable for any
        reason, it will not be returned. In other words, not every
        namespace given is guaranteed to have an output.

    Args:
        namespaces (iter[str]):
            The dot-separated strings to check. e.g. "foo.bar.bazz".

    Returns:
        set[str]: The file paths on-disk where the namespaces point to.

    """
    paths = set()

    for namespace in namespaces:
        try:
            module = _get_nearest_module(namespace.get_namespace())
        except Exception:  # pylint: disable=broad-except
            continue

        if not module:
            _LOGGER.error(
                'No parent module could be found for namespace "%s".', namespace
            )

            continue

        try:
            paths.add(os.path.realpath(module.__file__))
        except AttributeError:
            # This happens whenever `module` is a built-in, such as
            # :mod:`sys`. Just ignore this exception.
            #
            _LOGGER.warning('Module "%s" has no file path.', module)

            continue
        except Exception:
            _LOGGER.exception('Module "%s" could not be imported.', module)

            raise

    return paths
