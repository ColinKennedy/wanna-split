def insert_or_append(node, graph, assignment, attribute):
    if assignment:
        if hasattr(node, 'children'):
            node.children[0].prefix = ' '
        assignment.children[-1] = node
        return graph
    nodes = graph.children
    index = _ATTRIBUTES.index(attribute)
    if index == 0:
        raise ValueError('Attribute "{attribute}" cannot be 0.'.format(attribute=attribute))
    output_index = -1
    previous = index - 1
    while previous >= 0 and output_index == -1:
        attribute_to_find = _ATTRIBUTES[previous]
        for index, sibling in enumerate(nodes):
            if parso_utility.find_assignment_nodes(attribute_to_find, sibling, inclusive=True):
                output_index = index + 1
            elif parso_utility.find_definition_nodes(attribute_to_find, nodes):
                output_index = index + 1
        previous -= 1
    index = output_index
    if index == -1:
        graph.children.append(tree.PythonNode('assignment', [tree.String('{attribute} = '.format(attribute=attribute), (0, 0), prefix='\n\n')] + [node]))
        return graph
    _kill_suffix(graph.children[index - 1])
    graph.children.insert(index, tree.PythonNode('assignment', [tree.String('{attribute} = '.format(attribute=attribute), (0, 0), prefix='\n\n')] + [node]))
    nodes = graph.children
    try:
        marker = nodes[index + 1]
    except IndexError:
        pass
    else:
        following = node_seek.get_node_with_first_prefix(marker)
        if isinstance(following, tree.EndMarker):
            following.prefix = ''
        elif hasattr(following, 'prefix'):
            following.prefix = '\n\n'
    return graph
