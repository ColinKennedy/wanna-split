def failure_detail_from_graph(graph):
    cycled_edge = next((k for k, v in graph.edge_properties.items() if v['label'] == 'CYCLE'), None)
    if cycled_edge:
        messages = ['Resolve paths starting from initial requests to cycle:']
        for init_request in _iter_init_request_nodes(graph):
            node = init_request
            visited = list()
            while True:
                visited.append(node)
                down = next((ne for ne in graph.node_neighbors[node] if ne not in visited), None)
                if down in cycled_edge:
                    visited.append(down)
                    break
                if down is None:
                    break
                node = down
            line = '  %s' % _get_node_label(graph, visited[0])
            for node in visited[1:]:
                if not _is_request_node(graph, node):
                    line += ' --> %s' % _get_node_label(graph, node)
            messages.append(line)
        return '\n'.join(messages)
    conflicted_edge = next((k for k, v in graph.edge_properties.items() if v['label'] == 'CONFLICT'), None)
    if conflicted_edge:
        messages = ['Resolve paths starting from initial requests to conflict:']
        for init_request in _iter_init_request_nodes(graph):
            node = init_request
            visited = list()
            while True:
                visited.append(node)
                down = next((ne for ne in graph.node_neighbors[node] if ne not in visited), None)
                if down is None:
                    break
                node = down
            line = '  %s' % _get_node_label(graph, visited[0])
            for node in visited[1:]:
                if not _is_request_node(graph, node):
                    line += ' --> %s' % _get_node_label(graph, node)
                if _is_request_node(graph, node) and node in conflicted_edge:
                    line += ' --> %s' % _get_node_label(graph, node)
                    break
            messages.append(line)
        return '\n'.join(messages)
    return ''
