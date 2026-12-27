def parse_arguments(text):
    """Convert user-provided CLI text into something that `move_break` can run with.

    Args:
        text (list[str]):
            The user-provided tokens from command-line. It's the user's
            raw input but split by-spaces.

    Raises:
        ValueError: If the user gives an unsupported import type.

    Returns:
        :attr:`move_break.cli.Configuration`:
            A fully parsed and clean user input. This object provides
            all the arguments needed to call :func:`.move_imports`.

    """
    arguments = _parse_arguments(text)
    paths = set()

    fallback_directory = os.getcwd()

    for path in arguments.paths:
        paths.update(finder.expand_paths(path, fallback_directory))

    namespaces = _expand_namespaces(arguments.namespaces)
    import_types = _expand_types(arguments.types)
    allowed_import_types = import_registry.get_plugin_types()
    remaining_types = import_types - allowed_import_types

    if remaining_types:
        raise ValueError(
            'Types "{remaining_types}" are not valid. '
            'Allowed types are "{allowed_import_types}".'
            "".format(
                remaining_types=remaining_types,
                allowed_import_types=allowed_import_types,
            )
        )

    return Configuration(
        paths,
        namespaces,
        arguments.partial_matches,
        arguments.types,
        arguments.aliases,
        arguments.continue_on_syntax_error,
    )
