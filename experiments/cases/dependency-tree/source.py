def _recurse_dependencies(dependency_query, node, context):
    output = {}
    package = context.get_resolved_package(node.name)
    if not package:
        try:
            package = next(packages.iter_packages(node.name, range_=node.range, paths=context.package_paths))
        except StopIteration:
            raise exception.NoPackage('Package "{request}" could not be found in "{context.package_paths}".'.format(request=node, context=context))
    for request in dependency_query(package):
        if request.ephemeral:
            continue
        if request.conflict:
            continue
        output[request.name] = _recurse_dependencies(dependency_query, request, context)
    return output
