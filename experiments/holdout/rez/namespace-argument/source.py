def _validate_text(text: str) -> namespacer.PythonPackageItem:
    """Make sure ``text`` matches ``"namespace:folder/"`` or ``"namespace:folder"``.

    Args:
        text: Raw user input to parse for parts.

    Raises:
        UserInputError: If ``text`` is malformed.

    Returns:
        The parsed output.

    """
    parts = []

    for part in text.split(_CLI_ARGUMENT_NAMESPACE_SEPARATOR):
        part = part.strip()

        if part:
            parts.append(part)

    if not parts:
        raise exceptions.UserInputError(
            'Text cannot be empty. Expected "some_root.namespace:python_folder/".'
        )

    if len(parts) != 2:
        raise exceptions.UserInputError(
            'Text "{text}" must be namespace:subfolder. '
            'Expected "some_root.namespace:python_folder/"'.format(
                text=text,
            )
        )

    namespace_text = parts[0]
    namespace_parts = namespace_text.split(_PYTHON_NAMESPACE_SEPARATOR)

    return namespacer.PythonPackageItem(namespace_text, namespace_parts, parts[1])
