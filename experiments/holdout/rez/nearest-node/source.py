def _find_nearest_node_index(nodes, attribute):
    """Get the position used to insert `attribute` into the final Rez package.py file.

    Args:
        nodes (iter[:class:`parso.python.tree.PythonNode`]):
            The direct children of a Rez package.py which will be
            used to search for the right index for `attribute` to be inserted.
        attribute (str):
            The name of the Rez-related object to use.

    Raises:
        ValueError: If `attribute` is not a valid Rez attribute.

    Returns:
        int: A positive, non-zero number that will be used to insert an attribute later.

    """
    index = _ATTRIBUTES.index(attribute)

    if index == 0:
        raise ValueError(
            'Attribute "{attribute}" cannot be 0.'.format(attribute=attribute)
        )

    output_index = -1
    previous = index - 1

    while previous >= 0 and output_index == -1:
        attribute_to_find = _ATTRIBUTES[previous]

        for index, node in enumerate(nodes):
            if parso_utility.find_assignment_nodes(
                attribute_to_find, node, inclusive=True
            ):
                output_index = index + 1
            elif parso_utility.find_definition_nodes(attribute_to_find, nodes):
                output_index = index + 1

        previous -= 1

    return output_index
