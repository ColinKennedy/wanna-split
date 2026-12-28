def main(text):
    parser = argparse.ArgumentParser(description="Change a Rez package's imports and then bump the require Rez version(s).")
    parser.add_argument('command', help='The full command to pass to move_break.')
    parser.add_argument('-r', '--requirements', action='append', required=True, help='A package and namespace(s) to possibly add to the current Rez package.')
    parser.add_argument('-d', '--deprecate', action='append', required=True, help='A requirement of the current package and namespace(s) to possibly remove.')
    parser.add_argument('-n', '--no-bump', action='store_true', help="If added, don't bump the minor version of the Rez package, even if it was modified.")
    parser.add_argument('-p', '--package-directory', default='.', help='The path (relative to absolute) to the Rez package that will be modified.')
    parser.add_argument('--force-requirements-bump', action='store_true', help='When enabled, even if no Python modules have changed, the requirement versions are bumped.')
    arguments = parser.parse_args(text)
    if arguments.no_bump and arguments.force_requirements_bump:
        raise exception.InvalidInput('You cannot specify --no-bump and --force-requirements-bump at the same time.')
    items = _clean_items(arguments.requirements)
    output = collections.defaultdict(set)
    for package_and_namespaces in items:
        parts = _split_package_and_namespaces(package_and_namespaces)
        family = parts[0]
        imports = parts[1:]
        if not imports:
            raise exception.InvalidInput('Text "{package_and_namespaces}" must be a list of Rez package + at least one Python namespace.'.format(package_and_namespaces=package_and_namespaces))
        family = requirement.Requirement(family)
        output[family].update(imports)
    requirements = list(output.items())
    items = _clean_items(arguments.deprecate)
    output = collections.defaultdict(set)
    for package_and_namespaces in items:
        parts = _split_package_and_namespaces(package_and_namespaces)
        family = parts[0]
        imports = parts[1:]
        if not imports:
            raise exception.InvalidInput('Text "{package_and_namespaces}" must be a list of Rez package + at least one Python namespace.'.format(package_and_namespaces=package_and_namespaces))
        family = requirement.Requirement(family)
        output[family].update(imports)
    deprecate = list(output.items())
    path = _clean(arguments.package_directory)
    if os.path.isabs(path):
        package_directory = path
    else:
        current = os.getcwd()
        package_directory = os.path.normpath(os.path.join(current, path))
    if not os.path.isdir(package_directory):
        raise exception.MissingDirectory('Directory "{package_directory}" does not exist.'.format(package_directory=package_directory))
    package = finder.get_nearest_rez_package(package_directory)
    if not package:
        raise exception.InvalidDirectory('Directory "{package_directory}" does not define a Rez package.'.format(package_directory=package_directory))
    command = arguments.command.strip('"').strip("'")
    command_configuration = cli.parse_arguments(shlex.split(command))
    moves = command_configuration.namespaces
    old_imports = [namespaces for _, namespaces in deprecate]
    new_imports = [namespaces for _, namespaces in requirements]

    def _is_included(namespace, moves):
        for package_namespaces in moves:
            if replacer.is_matching_namespace(namespace, package_namespaces):
                return True
        return False
    missing_olds = set()
    missing_news = set()
    for old_namespace, new_namespace in moves:
        if not _is_included(old_namespace, old_imports):
            missing_olds.add(old_namespace)
        if not _is_included(new_namespace, new_imports):
            missing_news.add(new_namespace)
    if missing_olds:
        raise exception.MissingNamespaces('Python namespaces "{namespaces}" are defined but not linked to a Rez package. Please add them to --deprecate'.format(namespaces=sorted(missing_olds)))
    if missing_news:
        raise exception.MissingNamespaces('Python namespaces "{namespaces}" are defined but not linked to a Rez package. Please add them to --requirements'.format(namespaces=sorted(missing_news)))
    replacer.replace(package, command_configuration, deprecate, requirements, bump=not arguments.no_bump, force_requirements_bump=arguments.force_requirements_bump)
