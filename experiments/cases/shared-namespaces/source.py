def build_shared_python_packages(source: str, destination: str, items: typing.Iterable[namespacer.PythonPackageItem], symlink: bool=linker.must_symlink(), symlink_folders: bool=linker.must_symlink_folders(), symlink_files: bool=linker.must_symlink_files()) -> None:
    for entry in items:
        namespace = entry.namespace_parts
        name = entry.relative_path
        source_path = os.path.join(source, name)
        destination_path = os.path.join(destination, name)
        if namespace:
            namespaces = namespace
            root = destination_path
            directories = [os.path.join(root, *namespaces[:index]) for index in range(1, len(namespaces) + 1)]
            parent = directories[-1]
            if not os.path.isdir(parent):
                os.makedirs(parent)
            for directory in directories:
                _make_shared_python_init(directory)
            destination_path = parent
        _LOGGER.info('Copying Python package "%s" source to "%s" destination', source_path, destination_path)
        command = _copy_file_or_folder
        if not os.path.exists(source_path):
            raise RuntimeError('Path "{source}" does not exist. Cannot continue.'.format(source=source_path))
        if symlink or (symlink_folders and os.path.isdir(source_path)) or (symlink_files and os.path.isfile(source_path)):
            _LOGGER.info('Creating "%s" symlink.', destination_path)
            remove(destination_path)
            os.symlink(source_path, destination_path)
        else:
            _LOGGER.info('Running command "%s" on "%s".', command, destination_path)
            command(source_path, destination_path)
