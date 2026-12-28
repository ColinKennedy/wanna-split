def _build(package, install_path, directory, quiet=False):
    """Build the given Rez `package` to the given `install_path`.

    Args:
        package (:class:`rez.developer_package.DeveloperPackage`):
            The package to build.
        install_path (str):
            The absolute directory on-disk to build the package at.
            This path represents a path that you might add to the
            REZ_PACKAGES_PATH environment variable (for example) so it
            should not contain the package's name or version.
        packages_path (list[str], optional):
            The paths that will be used to search for Rez packages while
            building. This is usually to make it easier to find package
            dependencies. If `packages_path` is not defined, Rez will
            use its default paths. Default is None.
        quiet (bool, optional):
            If True, Rez won't print anything to the terminal while
            If building. False, print everything. Default is False.

    Raises:
        RuntimeError: If the package fails to build for any reason.

    Returns:
        :class:`rez.developer_package.DeveloperPackage`:
            The package the represents the newly-built package.

    """
    system = build_system.create_build_system(directory, package=package, verbose=True)

    builder = build_process_.create_build_process(
        "local",  # See :func:`rez.build_process_.get_build_process_types` for possible values
        directory,
        build_system=system,
        verbose=not quiet,
        quiet=quiet,
    )

    _LOGGER.info('Now building package "%s".', package)

    if quiet:
        context = silencer.get_context()
    else:
        context = _null_context()

    with context:
        number_of_variants_visited = builder.build(
            clean=True, install=True, install_path=install_path
        )

    if not number_of_variants_visited:
        raise RuntimeError(
            'Building "{package}" failed. No variants were installed.'.format(
                package=package
            )
        )

    if not os.listdir(install_path):
        raise RuntimeError(
            'Package "{package}" has an installed variant '
            "but no files were written to-disk.".format(package=package)
        )

    return packages_.get_developer_package(
        os.path.join(install_path, package.name, str(package.version))
    )
