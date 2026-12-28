def get_comment_pairs(nodes):
    pairs = dict()
    for index, node in enumerate(nodes):
        requirement = _get_requirement_text(node)
        if not requirement:
            continue
        comma_exists = False
        for next_node in nodes[index + 1:]:
            if isinstance(next_node, tree.Operator) and next_node.value == ',':
                comma_exists = True
                comment = _get_comment_from_node(next_node)
                if comment and _is_comma_on_next_lines(next_node):
                    break
            if not comma_exists:
                continue
            comment = _get_comment_from_node(next_node)
            if comment and comma_exists and _is_comment_on_same_line(next_node):
                break
            elif comment and (not comma_exists) and _is_comma_on_next_lines(next_node):
                break
            text = _get_requirement_text(next_node)
            if text:
                comment = ''
                break
        else:
            comment = ''
        if not comment:
            comment = _get_multi_line_comment(node)
        pairs[requirement] = comment
    return pairs
