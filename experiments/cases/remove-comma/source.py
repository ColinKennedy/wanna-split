def _remove_comma(node):

    def _is_comma(node):
        return isinstance(node, tree.Operator) and node.value == ','

    def _get_alias(node):
        parent = node.parent
        if not isinstance(parent, tree.PythonNode):
            return None
        if not any((node for node in parent.children if _is_alias(node))):
            return None
        return parent.children[-1]

    def _remove_trailing_node(node):
        if _is_comma(node):
            del node.parent.children[-1]
    current = node
    previous = None
    parents = []
    while previous != current:
        if isinstance(current, tree.ImportFrom):
            break
        previous = current
        current = current.parent
        parents.append(current)
    parent = parents[-2]
    alias = _get_alias(node)
    try:
        index = parent.children.index(node)
    except ValueError:
        index = 0
    if index + 1 > len(parent.children):
        del parent.children[index - 1]
        del parent.children[index - 1]
        return alias
    del parent.children[index]
    children = parent.children
    if index == len(children):
        _remove_trailing_node(children[-1])
        return alias
    if children:
        commas = [index_ for index_, node in enumerate(children) if _is_comma(node)]
        comma_occurrence_index = index // 2
        real_comma_index = commas[comma_occurrence_index]
        del parent.children[real_comma_index]
    return alias
