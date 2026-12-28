# rez_developer_packages 33d13d42 rez_python_compatibility/python/python_compatibility/import_parser.py
# inline: _make_absolute.path -> directory
def _resolve_to_absolute(modules, path):
    """Change the given module imports into absolute imports.

    Args:
        modules (iter[:class:`.Module`]):
            Absolute or relative imports.
        path (str):
            The absolute path to a Python file or folder. This path is
            assumed importable somewhere in the user's PYTHONPATH.

    Returns:
        list[:class:`.Module`]: The found Python imports.

    """
    output = []

    for module in modules:
        namespace = module.get_namespace()

        if not _is_relative_namespace(namespace):
            output.append(module)

            continue

        absolute_namespace = _make_absolute(namespace, path)
        module_ = copy.deepcopy(module)
        module_.set_from_namespace(absolute_namespace)
        output.append(module_)

    return output


def _make_absolute(namespace, path):
    """Convert a Python namespace into an absolute namespace.

    Args:
        namespace (str):
            The relative Python path to make into an absolute path. If
            the path is already absolute, it is returned, unmodified.
        path (str):
            The absolute path to a Python file or folder. This path is
            assumed importable somewhere in the user's PYTHONPATH.

    Returns:
        str: The found absolute path.

    """
    if not namespace.startswith("."):
        return namespace

    beginning = namespace[: len(namespace) - len(namespace.lstrip("."))]
    parents = len(beginning)

    for _ in range(parents):
        path = os.path.dirname(path)

    root_namespace = _find_first_pythonpath_root_namespace(path)

    return root_namespace + "." + namespace.lstrip(".")
