def _resolve_to_absolute(modules, path):
    output = []
    for module in modules:
        namespace = module.get_namespace()
        if not _is_relative_namespace(namespace):
            output.append(module)
            continue
        directory = path
        if not namespace.startswith('.'):
            absolute_namespace = namespace
        else:
            beginning = namespace[:len(namespace) - len(namespace.lstrip('.'))]
            parents = len(beginning)
            for _ in range(parents):
                directory = os.path.dirname(directory)
            root_namespace = _find_first_pythonpath_root_namespace(directory)
            absolute_namespace = root_namespace + '.' + namespace.lstrip('.')
        module_ = copy.deepcopy(module)
        module_.set_from_namespace(absolute_namespace)
        output.append(module_)
    return output
