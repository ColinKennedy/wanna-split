# rez_developer_packages 33d13d42 rez_dependency/python/rez_dependency/cli.py
def _print_levels(namespace):
    """Print all dependencies by-depth, as flat lists.

    Args:
        namespace (argparse.Namespace):
            The parsed user arguments to query from. e.g. :ref:`--build-requires`.

    """
    context = _get_context(namespace)
    query_using = _get_query_type(namespace)
    tree = tree_accumulator.collect_tree(context, query_using=query_using)

    streamer.printer("\n".join(display_levels.get_lines(tree)))


def _get_context(namespace):
    """rez.resolvedContext.ResolvedContext: Find packages from a request + paths."""
    context = resolved_context.ResolvedContext(
        namespace.request, package_paths=namespace.packages_path
    )

    if context.success:
        return context

    raise exception.InvalidContext(
        'Request + Packages path "{namespace.request} + {namespace.packages_path}" '
        "could not resolve.".format(namespace=namespace)
    )


def _get_query_type(namespace):
    """Get every dependency query from ``namespace``.

    Args:
        namespace (argparse.Namespace):
            The parsed user arguments to query from. e.g. :ref:`--build-requires`.

    Returns:
        list[callable[rez.packages.Package]] -> list[rez.utils.formatting.PackageRequest]:  # pylint: disable=line-too-long
            Given some package, query it for requirements.

    """
    output = []

    if namespace.build_requires:
        output.append(tree_accumulator.get_attribute_getter("build_requires"))

    if namespace.private_build_requires:
        output.append(tree_accumulator.get_attribute_getter("private_build_requires"))

    if output:
        output.insert(0, tree_accumulator.get_attribute_getter("requires"))

    return output
