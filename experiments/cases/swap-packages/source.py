def replace(package, configuration, deprecate, requirements, bump=True, force_requirements_bump=False):
    overwritten_paths = move_break_api.move_imports(configuration.paths, configuration.namespaces, partial=configuration.partial_matches, import_types=configuration.types, aliases=configuration.aliases, continue_on_syntax_error=configuration.continue_on_syntax_error)
    if not overwritten_paths and (not force_requirements_bump):
        return
    imported_namespaces = dependency_analyzer.get_imported_namespaces(configuration.paths, convert_relative_imports=False)
    namespaces = {module.get_namespace() for module in imported_namespaces}
    packages_to_remove = set()
    for package_, package_namespaces in deprecate:
        if _is_package_needed(package_namespaces, namespaces):
            continue
        packages_to_remove.add(package_.name)
    if packages_to_remove:
        with open(package.filepath, 'r') as handler:
            code = handler.read()
        new_code = api.remove_from_attribute('requires', list(packages_to_remove), code)
        with filesystem.make_path_writable(os.path.dirname(os.path.dirname(package.filepath))):
            with serialise.open_file_for_write(package.filepath) as handler:
                handler.write(new_code)
    force = force_requirements_bump
    packages_to_add = set()
    if force:
        existing = set((requirement.name for requirement in package.requires or []))
        packages_to_add = set((str(package_) for package_, _ in requirements if package_.name in existing))
    else:
        for package_, package_namespaces in requirements:
            if not _is_package_needed(tuple(package_namespaces), namespaces):
                continue
            packages_to_add.add(str(package_))
    if not packages_to_add:
        changed = False
    else:
        with open(package.filepath, 'r') as handler:
            code = handler.read()
        new_code = api.add_to_attribute('requires', list(packages_to_add), code)
        with filesystem.make_path_writable(os.path.dirname(os.path.dirname(package.filepath))):
            with serialise.open_file_for_write(package.filepath) as handler:
                handler.write(new_code)
        changed = True
    if bump and changed and package.version:
        rez_bump_api.bump(package, minor=1, normalize=True)
