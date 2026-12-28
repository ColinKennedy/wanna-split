# rez_developer_packages 33d13d42 rez_documentation_check/python/rez_documentation_check/core/sphinx_helper.py
def replace_intersphinx_mapping(links, path):
    """Replace or append ``intersphinx_mapping`` with the `links` data.

    Args:
        links (dict[str, str or tuple[str, str or NoneType]]):
            The key / URL pairs that link to other Sphinx documentation projects.
        path (str):
            The path to a conf.py file on-disk that will be appended to.

    Raises:
        :class:`.SphinxFileBroken`: If `path` is not a valid Python file.

    """
    try:
        module = conf_manager.import_conf_file(path)
    except SyntaxError:
        raise exceptions.SphinxFileBroken(
            'conf.py "{path}" has a syntax error. Cannot continue.'.format(path=path)
        )

    if hasattr(module, "intersphinx_mapping"):
        _replace_inline(links, path)

        return

    _append_to_end(links, path)


def _replace_inline(links, path):
    """Update every ``intersphinx_mapping`` assignment with the given `links`.

    Args:
        links (dict[str, str or tuple[str, str or NoneType]]): The key / URL pairs
            that link to other Sphinx documentation projects.
        path (str): The path to a conf.py file on-disk that will be appended to.

    """
    with open(path, "r") as handler:
        code = handler.read()

    graph = parso.parse(code)

    for node in _iter_nested_children(graph):
        if not _is_intersphinx_assignment(node):
            continue

        _change_intersphinx_assignments(node, links)

    with open(path, "w") as handler:
        handler.write(graph.get_code())


def _append_to_end(links, path):
    """Add the ``intersphinx_mapping`` to the end of a conf.py file.

    Args:
        links (dict[str, str or tuple[str, str or NoneType]]): The key / URL pairs
            that link to other Sphinx documentation projects.
        path (str): The path to a conf.py file on-disk that will be appended to.

    """
    with open(path, "r") as handler:
        code = handler.read()
        needs_newline = code and not code.endswith(os.linesep)

    with open(path, "a") as handler:
        text = (
            _INTERSPHINX_TEMPLATE.format(
                intersphinx_mapping=pprint.pformat(links, indent=4)
            )
            + "\n"
        )

        if needs_newline:
            text = "\n" + text

        handler.write(text)
