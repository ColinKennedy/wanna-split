def get_dependency_paths(directories):
    missing = set()
    for directory in directories:
        if not os.path.isdir(directory):
            missing.add(directory)
    if missing:
        raise NotImplementedError('Paths "{missing}" are not valid directories.'.format(missing=missing))
    convert_relative_imports = True
    namespaces = set()
    names = set()
    for root in directories:
        for path in packaging.iter_python_files(root):
            try:
                namespaces = import_parser.get_namespaces_from_file(path, absolute=convert_relative_imports)
            except SyntaxError:
                _LOGGER.exception('Could not load "%s" due to a syntax error', path)
                continue
            for namespace in namespaces:
                namespace_text = namespace.get_namespace()
                if not convert_relative_imports and namespace_text.startswith('.'):
                    continue
                if namespace_text not in names:
                    names.add(namespace_text)
                    namespaces.add(namespace)
    paths = set()
    for namespace in namespaces:
        try:
            module = _get_nearest_module(namespace.get_namespace())
        except Exception:
            continue
        if not module:
            _LOGGER.error('No parent module could be found for namespace "%s".', namespace)
            continue
        try:
            paths.add(os.path.realpath(module.__file__))
        except AttributeError:
            _LOGGER.warning('Module "%s" has no file path.', module)
            continue
        except Exception:
            _LOGGER.exception('Module "%s" could not be imported.', module)
            raise
    return paths
