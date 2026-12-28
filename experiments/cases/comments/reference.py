# rez_developer_packages 33d13d42 rez_lint/python/rez_lint/core/parso_comment_helper.py
# inline: _get_inline_comment.node -> next_node
def get_comment_pairs(nodes):
    """Get every string and its comment.

    Args:
        nodes (list[:class:`parso.python.tree.PythonBaseNode`]):
            The parsed code of a Python file. This will usually be the
            ``requires`` list that just about every package.py defines.

    Returns:
        dict[str, str]:
            The string or variable name and its commented value.
            e.g. {"rez-2+": "The best thing to happen since sliced bread!"}.

    """
    pairs = dict()

    for index, node in enumerate(nodes):
        requirement = _get_requirement_text(node)

        if not requirement:
            continue

        comment = _get_inline_comment(index, nodes)

        if not comment:
            comment = _get_multi_line_comment(node)

        pairs[requirement] = comment

    return pairs


def _get_inline_comment(index, nodes):
    """Return a user comment for a Rez requirement.

    This function assumes that users have written comments like this

    .. code-block :: python

        requires = [
            "my_package",  # Some comment here
        ]

    Args:
        index (int):
            The starting position to use when looking for comments. is
            position should typically be the parso node that targets the
            "my_package" requirement string.
        nodes (list[:class:`parso.python.tree.PythonBaseNode`]):
            The parso nodes that make up the rest of ``requires``
            definition, all the way to the ending "]" operator.

    Returns:
        str: The found comment, if any.

    """
    # And the comments are added as prefixes to those nodes.
    #
    # So to get an in-line comment, we actually need to search
    # beyond the current node.
    #
    #
    comma_exists = False

    for node in nodes[index + 1 :]:
        if isinstance(node, tree.Operator) and node.value == ",":
            comma_exists = True
            comment = _get_comment_from_node(node)

            if comment and _is_comma_on_next_lines(node):
                return comment

        if not comma_exists:
            continue

        comment = _get_comment_from_node(node)

        if comment and comma_exists and _is_comment_on_same_line(node):
            return comment
        elif comment and (not comma_exists) and _is_comma_on_next_lines(node):
            return comment

        text = _get_requirement_text(node)

        if text:
            return ""

    return ""
