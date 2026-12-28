# rez_developer_packages 33d13d42 rez_build_helper/python/rez_build_helper/filer.py
# inline: _run_command.source -> source_path
# inline: _run_command.destination -> destination_path
def build_shared_python_packages(  # pylint: disable=too-many-arguments,too-many-positional-arguments
    source: str,
    destination: str,
    items: typing.Iterable[namespacer.PythonPackageItem],
    symlink: bool = linker.must_symlink(),
    symlink_folders: bool = linker.must_symlink_folders(),
    symlink_files: bool = linker.must_symlink_files(),
) -> None:
    """Copy or symlink all items in ``source`` to ``destination``.

    Args:
        source:
            The absolute path to the root directory of the Rez package.
        destination:
            The location where the built files will be copied or symlinked from.
        items:
            The local paths to every item in `source` to copy / symlink. Default is None.
        symlink:
            If True, symlinking will always happen. It implies
            If ``symlink_folders`` and ``symlink_files`` are both True.
            If False, symlinking is not guaranteed to always happen.
        symlink_folders:
            If True and ``source`` is a folder, make a symlink from
            ``destination`` which points back to ``source``. If False,
            run ``command`` instead.
        symlink_files:
            If True and ``source`` is a file, make a symlink from
            ``destination`` which points back to ``source``. If False,
            run ``command`` instead.

    """
    for entry in items:
        namespace = entry.namespace_parts
        name = entry.relative_path

        source_path = os.path.join(source, name)
        destination_path = os.path.join(destination, name)

        if namespace:
            destination_path = _make_shared_namespace(namespace, destination_path)

        _LOGGER.info(
            'Copying Python package "%s" source to "%s" destination',
            source_path,
            destination_path,
        )

        _run_command(
            _copy_file_or_folder,
            source_path,
            destination_path,
            symlink,
            symlink_folders,
            symlink_files,
        )


def _make_shared_namespace(namespaces: typing.List[str], root: str) -> str:
    """Recursively create shared namespaces for ``namespaces``, starting at ``root``.

    Args:
        namespaces: Each Python folder to create. e.g. ``["top", "other"]``.
        root: An absolute directory to begin a Python shared namespace.

    Returns:
        The inner-most sub-directory of ``namespaces``.

    """
    directories = [
        os.path.join(root, *namespaces[:index])
        for index in range(1, len(namespaces) + 1)
    ]

    parent = directories[-1]

    if not os.path.isdir(parent):
        os.makedirs(parent)

    for directory in directories:
        _make_shared_python_init(directory)

    return parent


def _run_command(  # pylint: disable=too-many-arguments,too-many-positional-arguments
    command: typing.Callable[[str, str], None],
    source: str,
    destination: str,
    symlink: bool = linker.must_symlink(),
    symlink_folders: bool = linker.must_symlink_folders(),
    symlink_files: bool = linker.must_symlink_files(),
) -> None:
    """Run a commany or symlink instead, depending on the given input.

    Args:
        command:
            Some function to run if it's determined to not do a symlink.
        source:
            Some absolute path to a file or folder on-disk.
        destination:
            The absolute path to where generated content will go.
        symlink:
            If True, symlinking will always happen. It implies
            If ``symlink_folders`` and ``symlink_files`` are both True.
            If False, symlinking is not guaranteed to always happen.
        symlink_folders:
            If True and ``source`` is a folder, make a symlink from
            ``destination`` which points back to ``source``. If False,
            run ``command`` instead.
        symlink_files:
            If True and ``source`` is a file, make a symlink from
            ``destination`` which points back to ``source``. If False,
            run ``command`` instead.

    Raises:
        RuntimeError: If ``source`` does not exist.

    """
    if not os.path.exists(source):
        raise RuntimeError(
            'Path "{source}" does not exist. Cannot continue.'.format(source=source)
        )

    if (
        symlink
        or (symlink_folders and os.path.isdir(source))
        or (symlink_files and os.path.isfile(source))
    ):
        _LOGGER.info('Creating "%s" symlink.', destination)
        remove(destination)
        os.symlink(source, destination)
    else:
        _LOGGER.info('Running command "%s" on "%s".', command, destination)
        command(source, destination)
