def __gather_package_data(arguments):
    patterns = arguments.ignore_patterns
    packages_path = arguments.packages_path
    search_packages_path = arguments.search_packages_path

    def _read_patterns(path):
        try:
            with open(path, 'r') as handler:
                return set(handler.read().splitlines())
        except IOError:
            return set()
    ignore_patterns = set()
    for item in patterns:
        if os.path.isfile(item) or os.path.isabs(item):
            ignore_patterns.update(_read_patterns(item))
        else:
            ignore_patterns.add(item)
    if isinstance(packages_path, six.string_types):
        packages_path = packages_path.split(os.pathsep)
    if isinstance(search_packages_path, six.string_types):
        search_packages_path = search_packages_path.split(os.pathsep)
    rez_packages = set(arguments.rez_packages)
    package_finder = registry.get_package_finder(arguments.command)
    found_packages = []
    packages, invalid_packages, skips = package_finder(paths=packages_path + search_packages_path)
    for package in packages:
        if rez_packages and package.name not in rez_packages:
            skips.append(package)
        else:
            found_packages.append(package)
    patterns = ignore_patterns
    ignored = set()
    non_ignored = set()
    for found_package in found_packages:
        for pattern in patterns:
            if fnmatch.fnmatch(found_package.name, pattern):
                ignored.add((found_package, pattern))
                break
        else:
            non_ignored.add(found_package)
    ignored_packages, other_packages = (ignored, non_ignored)
    other_packages = sorted(other_packages, key=operator.attrgetter('name'))
    return (ignored_packages, other_packages, invalid_packages, skips)
