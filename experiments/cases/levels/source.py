def _print_levels(namespace):
    context = resolved_context.ResolvedContext(namespace.request, package_paths=namespace.packages_path)
    if not context.success:
        raise exception.InvalidContext('Request + Packages path "{namespace.request} + {namespace.packages_path}" could not resolve.'.format(namespace=namespace))
    output = []
    if namespace.build_requires:
        output.append(tree_accumulator.get_attribute_getter('build_requires'))
    if namespace.private_build_requires:
        output.append(tree_accumulator.get_attribute_getter('private_build_requires'))
    if output:
        output.insert(0, tree_accumulator.get_attribute_getter('requires'))
    query_using = output
    tree = tree_accumulator.collect_tree(context, query_using=query_using)
    streamer.printer('\n'.join(display_levels.get_lines(tree)))
