def _install(arguments):
    directory = arguments.tar_directory
    if directory == _NOT_SET:
        if 'PIP_BOY_TAR_LOCATION' not in os.environ:
            raise exceptions.MissingTarLocation('No --tar-directory was given and $PIP_BOY_TAR_LOCATION is missing.')
        directory = os.environ['PIP_BOY_TAR_LOCATION']
    if not os.path.isdir(directory):
        raise exceptions.BadTarLocation('Path "{directory}" is not a directory on-disk. Please check spelling and try again.'.format(directory=directory))
    arguments.tar_directory = directory
    destination = os.path.expanduser(os.path.expandvars(arguments.install_directory))
    if not os.path.isdir(destination):
        if arguments.no_make_folders:
            raise exceptions.MissingDestination('Path "{destination}" is not a directory. Please create it and try again.'.format(destination=destination))
        os.makedirs(destination)
    prefix = pather.normalize(tempfile.mkdtemp(prefix='rez_pip_boy_', suffix='_temporary_build_folder'))
    if not arguments.keep_temporary_files:
        atexit.register(functools.partial(shutil.rmtree, prefix))
    rez_pip_command = ['--install', arguments.request, '--python-version', arguments.python_version]
    _LOGGER.debug('Found "%s" rez-pip arguments.', rez_pip_command)
    text = rez_pip_command
    temporary_parser = argparse.ArgumentParser(description="A temporary parser to communicate with rez-pip's API.")
    cli_pip.setup_parser(temporary_parser)
    rez_pip_arguments = temporary_parser.parse_args(text)
    if arguments.hashed_variants:
        context = hashed_variant.do_nothing
    else:
        context = hashed_variant.force_unhashed_variants
    with _get_verbosity_context(not arguments.verbose), context():
        if not _is_older_rez(rez_pip_arguments):
            installed_variants, _ = pip.pip_install_package(rez_pip_arguments.PACKAGE, pip_version=rez_pip_arguments.pip_ver, python_version=rez_pip_arguments.py_ver, release=rez_pip_arguments.release, prefix=prefix, extra_args=rez_pip_arguments.extra)
        else:
            with rez_configuration.patch_local_packages_path(prefix):
                installed_variants, _ = pip.pip_install_package(rez_pip_arguments.PACKAGE, pip_version=rez_pip_arguments.pip_ver, python_version=rez_pip_arguments.py_ver, release=False)
    _LOGGER.debug('Found variants "%s".', installed_variants)
    for installed_variant in installed_variants:
        _LOGGER.info('Now installing variant "%s" to "%s" folder.', installed_variant, destination)
        variant = installed_variant.install(destination, dry_run=True)
        if variant:
            _LOGGER.info('Variant "%s" is already installed. Skipping.', variant)
            continue
        if arguments.no_dependencies:
            overrides = builder.get_no_dependencies_overrides()
        else:
            overrides = builder.get_normal_dependencies_overrides()
        destination_package = installed_variant.install(destination, overrides=overrides)
        filer.transfer(arguments.tar_directory, installed_variant)
        if arguments.no_dependencies:
            builder.add_build_file(destination_package)
