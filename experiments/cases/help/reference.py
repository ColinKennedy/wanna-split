# rez_developer_packages 33d13d42 rez_industry/python/rez_industry/core/adapters/help_adapter.py
# inline: _get_list_root.node -> assignment
# inline: _get_list_root.child -> candidate
# inline: _get_inner_list_entries.node -> root
# inline: _get_inner_list_entries.child -> candidate
# inline: _get_str_root.node -> assignment
# inline: _get_str_root.child -> candidate
class HelpAdapter(base.BaseAdapter):
    @staticmethod
    def _get_entries(assignment):
        """Find every help key + value entry from some "help" attribute.

        If `assignment` is invalid, this function may return an empty list.

        Args:
            assignment (:class:`parso.python.tree.ExprStmt`):
                The node that assigns the "help" attribute, which will
                be modified.

        Returns:
            list[:class:`parso.python.tree.PythonNode`]:
                The list node that is a parso "list of list of strs".

        """
        root = _get_list_root(assignment)

        if root:
            return _get_inner_list_entries(root)

        string_root = _get_str_root(assignment)

        if not string_root:
            return []

        if string_root.get_code().strip() in ("''", '""'):
            return []

        node = tree.PythonNode(
            "testlist_comp",
            [
                tree.String(
                    '"{rez_configuration.DEFAULT_HELP_LABEL}"'.format(
                        rez_configuration=rez_configuration
                    ),
                    (0, 0),
                ),
                tree.Operator(",", (0, 0)),
                string_root,
            ],
        )

        for child in node.children:
            child.parent = node

        return [node]


def _get_list_root(node):
    """Find the first node that could be considered the root of a "help" attribute.

    Args:
        node (:class:`parso.python.tree.ExprStmt`):
            A node that defines a "help" attribute and should contain a
            list of list of strings.

    Returns:
        :class:`parso.python.tree.PythonNode` or NoneType:
            The top of a list of list of strings, if any.

    """
    for child in node_seek.iter_nested_children(node):
        if _is_list_root_definition(child):
            return child

    return None


def _get_inner_list_entries(node):
    """Find the literal "help" entries of a node.

    Args:
        node (:class:`parso.python.tree.PythonBaseNode`):
            A parso object that (we assume) has 0+ child list parso
            objects. Each child found is returned.

    Returns:
        list[:class:`parso.python.tree.PythonNode`]:
            The found key / value "help" attribute entries, if any.

    """
    entries = []

    for child in node_seek.iter_nested_children(node):
        if not _is_list_root_definition(child):
            continue

        if any(
            child_ for child_ in child.children if isinstance(child_, tree.PythonNode)
        ):
            continue

        entries.append(child)

    return entries


def _get_str_root(node):
    """Find the first node that could be considered the root of a "help" attribute.

    Args:
        node (:class:`parso.python.tree.ExprStmt`):
            A node that defines a "help" attribute and should contain a
            string help URL or file path.

    Returns:
        :class:`parso.python.tree.PythonNode` or NoneType:
            The URL / file-path node, if any.

    """
    for child in node_seek.iter_nested_children(node):
        if isinstance(child, tree.String):
            return child

    return None
