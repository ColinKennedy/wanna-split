def _validate(attribute, data, code):
    """Check if `data` is right for `attribute`.

    Args:
        attribute (str): A Rez attribute to check for issues.
        data (object): Some object(s) to apply to `attribute`.
        code (str): The Rez package.py source code that will be parsed.

    Raises:
        ValueError:
            This function assume that there is something to add so
            `data` cannot be empty. Also, if a given Rez `attribute` is
            not supported or invalid, this function raises ValueError.

    Returns:
        tuple[:class:`parso.python.tree.Module`, :class:`.BaseAdapter`]:
            The parsed `code` and an object that can be used to process it.

    """
    if not data:
        raise ValueError(
            'Data "{data}" cannot be empty. Attribute "{attribute}" will not be modified.'
            "".format(data=data, attribute=attribute)
        )

    try:
        adapter_class = _ADAPTERS[attribute]
    except KeyError:  # pragma: no cover
        raise ValueError(
            'Attribute "{attribute}" is not supported. Options were "{_ADAPTERS}".'
            "".format(attribute=attribute, _ADAPTERS=sorted(_ADAPTERS))
        )

    if not isinstance(data, tree.BaseNode):
        reason_why_invalid = adapter_class.check_if_invalid(data)

        if reason_why_invalid:
            raise ValueError(
                'Data "{data}" is invalid. Reason "{reason_why_invalid}".'.format(
                    data=data, reason_why_invalid=reason_why_invalid
                )
            )

    return parso.parse(code), adapter_class
