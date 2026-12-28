def replace_intersphinx_mapping(links, path):
    try:
        module = conf_manager.import_conf_file(path)
    except SyntaxError:
        raise exceptions.SphinxFileBroken('conf.py "{path}" has a syntax error. Cannot continue.'.format(path=path))
    if hasattr(module, 'intersphinx_mapping'):
        with open(path, 'r') as handler:
            code = handler.read()
        graph = parso.parse(code)
        for node in _iter_nested_children(graph):
            if not _is_intersphinx_assignment(node):
                continue
            _change_intersphinx_assignments(node, links)
        with open(path, 'w') as handler:
            handler.write(graph.get_code())
        return
    with open(path, 'r') as handler:
        code = handler.read()
        needs_newline = code and (not code.endswith(os.linesep))
    with open(path, 'a') as handler:
        text = _INTERSPHINX_TEMPLATE.format(intersphinx_mapping=pprint.pformat(links, indent=4)) + '\n'
        if needs_newline:
            text = '\n' + text
        handler.write(text)
