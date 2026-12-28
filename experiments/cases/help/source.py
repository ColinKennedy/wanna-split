class HelpAdapter(base.BaseAdapter):

    @staticmethod
    def _get_entries(assignment):
        for candidate in node_seek.iter_nested_children(assignment):
            if _is_list_root_definition(candidate):
                root = candidate
                break
        else:
            root = None
        if root:
            entries = []
            for candidate in node_seek.iter_nested_children(root):
                if not _is_list_root_definition(candidate):
                    continue
                if any((child_ for child_ in candidate.children if isinstance(child_, tree.PythonNode))):
                    continue
                entries.append(candidate)
            return entries
        for candidate in node_seek.iter_nested_children(assignment):
            if isinstance(candidate, tree.String):
                string_root = candidate
                break
        else:
            string_root = None
        if not string_root:
            return []
        if string_root.get_code().strip() in ("''", '""'):
            return []
        node = tree.PythonNode('testlist_comp', [tree.String('"{rez_configuration.DEFAULT_HELP_LABEL}"'.format(rez_configuration=rez_configuration), (0, 0)), tree.Operator(',', (0, 0)), string_root])
        for child in node.children:
            child.parent = node
        return [node]
