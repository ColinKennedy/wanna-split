def __report(arguments, _):
    ignore_patterns, packages_path, search_packages_path = _resolve_arguments(arguments.ignore_patterns, arguments.packages_path, arguments.search_packages_path)
    rez_packages = set(arguments.rez_packages)
    package_finder = registry.get_package_finder(arguments.command)
    found_packages = []
    candidates, invalid_packages, skips = package_finder(paths=packages_path + search_packages_path)
    for package in candidates:
        if rez_packages and package.name not in rez_packages:
            skips.append(package)
        else:
            found_packages.append(package)
    ignored_packages, other_packages = _split_the_ignored_packages(found_packages, ignore_patterns)
    other_packages = sorted(other_packages, key=operator.attrgetter('name'))
    packages, invalids = worker.report(other_packages, maximum_repositories=arguments.maximum_repositories, maximum_rez_packages=arguments.maximum_rez_packages)
    invalids.extend(invalid_packages)
    if not ignored_packages:
        print('## No Rez package was set to be ignored')
        print('No data found')
    else:
        print('## Every package in this list was explicitly set to ignored by the user')
        for package, pattern in sorted(ignored_packages, key=_get_package_name):
            print('Package: {package.name} - Pattern: "{pattern}"'.format(package=package, pattern=pattern))
    print('\n')
    verbose = arguments.verbose
    if not skips:
        print('## No packages were skipped')
        print('Every found Rez package can be processed by the command.')
    else:
        print("## Packages were skipped from running a command. Here's the full list:")
        template = '{issue.package.name}: {issue.reason}'
        if verbose:
            template = '{issue.package.name}: {issue.path}: {issue.reason}'
        for issue in skips:
            print(template.format(issue=issue))
    print('\n')
    verbose = arguments.verbose
    if not invalids:
        print('## No Rez package was set as invalid.')
        print('Nothing is invalid. Which is a good thing!')
    else:
        print("## Some packages were marked as invalid. Here's why:")
        template = '{package.name}: {message}'
        if verbose:
            template = '{package.name}: {path} {message}: {full}'
        for message in sorted((template.format(package=error.get_package(), path=error.get_path(), message=str(error), full=error.get_full_message()) for error in invalids)):
            print(message)
    print('\n')
    verbose = arguments.verbose
    if not packages:
        print('## No Rez packages were found.')
        print('No data found')
    else:
        print('## Your command affects these Rez packages.')
        template = '{package.name}'
        if verbose:
            template = '{package.name}: {path}'
        for line in sorted((template.format(package=package, path=finder.get_package_root(package)) for package in packages)):
            print(line)
    sys.exit(0)
