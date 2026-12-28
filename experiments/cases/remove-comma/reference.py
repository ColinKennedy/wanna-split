# rez_developer_packages 33d13d42 move_break/python/move_break/core/parsers/import_from_adapter.py
# inline: _get_parents_up_to_import_from.node -> current
# inline: _get_parents_up_to_import_from => parents
def _remove_comma(node):
    """Delete a sibling comma, assuming that `node` comes from a from-import.

    Args:
        node (:class:`parso.python.tree.Name`): Some part of a Python from-import.

    """

    def _is_comma(node):
        return isinstance(node, tree.Operator) and node.value == ","

    def _get_alias(node):
        parent = node.parent

        if not isinstance(parent, tree.PythonNode):
            return None

        if not any(node for node in parent.children if _is_alias(node)):
            return None

        return parent.children[-1]

    def _remove_trailing_node(node):
        if _is_comma(node):
            del node.parent.children[-1]

    parent = _get_parents_up_to_import_from(node)[-2]
    alias = _get_alias(node)

    try:
        index = parent.children.index(node)
    except ValueError:
        index = 0

    if index + 1 > len(parent.children):
        # We're at the end of a sequence of imports e.g. "from foo import bar, bazz, another"
        del parent.children[index - 1]  # Delete the previous ","
        del parent.children[index - 1]  # Now delete the name

        return alias

    # We must be at the beginning or somewhere in the middle of the import.
    del parent.children[index]  # Remove the name
    children = parent.children

    if index == len(children):
        # We've removed the last import in an multi-import
        # e.g. Removing "fizz" from `from foo import bar, fizz`
        #
        # To prevent `from foo import bar,` - remove the trailing `,`
        #
        _remove_trailing_node(children[-1])

        return alias

    if children:
        commas = [index_ for index_, node in enumerate(children) if _is_comma(node)]
        comma_occurrence_index = index // 2
        real_comma_index = commas[comma_occurrence_index]

        del parent.children[real_comma_index]

    return alias


def _get_parents_up_to_import_from(node):
    # """Get the :class:`parso.python.tree.ImportFrom` parent of `node`."""
    previous = None
    parents = []

    while previous != node:
        if isinstance(node, tree.ImportFrom):
            return parents

        previous = node
        node = node.parent
        parents.append(node)

    return parents
