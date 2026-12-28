def _get_tests_data(graph):
    """Get all of the existing key / value information of a "tests" attribute.

    It's assumed that `graph` defines (or at least includes) a Rez
    package.py's contents.

    Args:
        graph (:class:`parso.python.tree.PythonBaseNode`):
            The root node that will be checked. Usually, this is a
            :class:`parso.python.tree.Module` but it doesn't have to be.

    Returns:
        dict[
            str,
            :class:`parso.python.tree.PythonBaseNode`
                or dict[str, :class:`parso.python.tree.PythonBaseNode`]
            ]:
            The existing tests data. If `graph` doesn't have assignment
            data then an empty dict is returned.

    """
    graph = copy.deepcopy(graph)

    try:
        assignment = parso_utility.find_assignment_nodes("tests", graph)[-1]
    except IndexError:
        return dict()

    node = _get_dict_maker_root(assignment)

    if not node and _is_empty_dict(assignment):
        return dict()

    pairs = _get_dict_maker_pairs(node)

    for key, value in pairs:
        key.prefix = ""
        key.value = key.value.strip("'\"")

        if hasattr(value, "children"):
            for child in value.children:
                if hasattr(child, "prefix"):
                    child.prefix = ""  # This will be reset later

        if hasattr(value, "prefix"):
            value.prefix = ""

    return {
        key.get_code(): _make_makeshift_node_dict(value)
        if _is_parso_dict_instance(value)
        else value
        for key, value in pairs
    }
