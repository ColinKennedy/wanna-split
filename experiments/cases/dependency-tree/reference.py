# rez_developer_packages 33d13d42 rez_dependency/python/rez_dependency/_core/tree_accumulator.py
# inline: _get_package.request -> node
def _recurse_dependencies(dependency_query, node, context):
    """Describe **upstream** dependencies, ending at ``node``.

    Args:
        dependency_query (callable[rez.packages.Package] -> iter[rez.utils.formatting.PackageRequest]):  # pylint: disable=line-too-long
            Given a Rez package, get its dependencies.
        node (rez.utils.formatting.PackageRequest):
            A Rez package name + range to search within ``context`` or the
            greater :ref:`packages_path` environment.
        context (rez.resolved_context.ResolvedContext):
            A Rez context which contains basic runtime :ref:`requires`.

    Returns:
        dict[str, dict[str, ...]]: A recursive tree of upstream dependencies.

    """
    output = {}

    package = _get_package(node, context)

    for request in dependency_query(package):
        if request.ephemeral:
            # request == ".some_ephemeral-1"
            continue

        if request.conflict:
            # request == "!some_excludeded_package-1.1+<2"
            continue

        output[request.name] = _recurse_dependencies(dependency_query, request, context)

    return output


def _get_package(request, context):
    """Find an appropriate Rez package for ``request``.

    If ``request`` describes a runtime :ref:`requires`, it will use ``context``
    to get the resolved Rez package back. But if ``request`` is a build-related
    requirement, the best possible match is returned instead (since you won't
    necessarily find it in ``context``).

    Args:
        request (rez.utils.formatting.PackageRequest):
            A Rez package name + range to search within ``context`` or the
            greater :ref:`packages_path` environment.
        context (rez.resolved_context.ResolvedContext):
            A Rez context which contains basic runtime :ref:`requires`.

    Raises:
        NoPackage: If no package for ``request`` could be found.

    Returns:
        rez.packages.Package:
            The found package in ``context`` or the next best thing.

    """
    package = context.get_resolved_package(request.name)

    if package:
        # `request` is in the resolve, so it must've been somewhere in `requires`
        # or the initial package request.
        #
        return package

    # `request` was not in the resolve, so it may have been in `build_requires` or
    # `private_build_requires`. Either way, find it.

    try:
        return next(
            packages.iter_packages(
                request.name,
                range_=request.range,
                paths=context.package_paths,
            )
        )
    except StopIteration:
        raise exception.NoPackage(
            'Package "{request}" could not be found in '
            '"{context.package_paths}".'.format(
                request=request,
                context=context,
            )
        )
