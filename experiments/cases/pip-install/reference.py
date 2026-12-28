# rez_developer_packages 33d13d42 rez_pip_boy/python/rez_pip_boy/cli.py
# inline: _pip_install.arguments -> rez_pip_arguments
def _install(arguments):
    """Download and install a pip package, using ``arguments``.

    Args:
        arguments (argparse.Namespace): The parsed user data to query from.

    Raises:
        MissingDestination: If the given directory doesn't exist.

    """
    _validate_tar_location(arguments)
    destination = os.path.expanduser(os.path.expandvars(arguments.install_directory))

    if not os.path.isdir(destination):
        if arguments.no_make_folders:
            raise exceptions.MissingDestination(
                'Path "{destination}" is not a directory. Please create it and try again.'
                "".format(destination=destination)
            )

        os.makedirs(destination)

    prefix = pather.normalize(
        tempfile.mkdtemp(prefix="rez_pip_boy_", suffix="_temporary_build_folder")
    )

    if not arguments.keep_temporary_files:
        atexit.register(functools.partial(shutil.rmtree, prefix))

    rez_pip_command = [
        "--install",
        arguments.request,
        "--python-version",
        arguments.python_version,
    ]

    _LOGGER.debug('Found "%s" rez-pip arguments.', rez_pip_command)

    rez_pip_arguments = _parse_rez_pip_arguments(rez_pip_command)

    context = _get_install_context(arguments)

    with _get_verbosity_context(not arguments.verbose), context():
        installed_variants = _pip_install(rez_pip_arguments, prefix)

    _LOGGER.debug('Found variants "%s".', installed_variants)

    for installed_variant in installed_variants:
        _LOGGER.info(
            'Now installing variant "%s" to "%s" folder.',
            installed_variant,
            destination,
        )
        variant = installed_variant.install(destination, dry_run=True)

        if variant:
            _LOGGER.info('Variant "%s" is already installed. Skipping.', variant)

            continue

        if arguments.no_dependencies:
            overrides = builder.get_no_dependencies_overrides()
        else:
            overrides = builder.get_normal_dependencies_overrides()

        destination_package = installed_variant.install(
            destination,
            overrides=overrides,
        )
        filer.transfer(arguments.tar_directory, installed_variant)

        if arguments.no_dependencies:
            builder.add_build_file(destination_package)


def _validate_tar_location(arguments):
    """Make sure ``--tar-directory`` was set or we have a fallback directory to use.

    Args:
        arguments (argparse.Namespace): The ``install`` sub-parser arguments.

    Raises:
        MissingTarLocation: If no tar directory was set.
        BadTarLocation: If a tar directory is found but it doesn't exist on-disk.

    """
    directory = arguments.tar_directory

    if directory == _NOT_SET:
        if "PIP_BOY_TAR_LOCATION" not in os.environ:
            raise exceptions.MissingTarLocation(
                "No --tar-directory was given and $PIP_BOY_TAR_LOCATION is missing."
            )

        directory = os.environ["PIP_BOY_TAR_LOCATION"]

    if not os.path.isdir(directory):
        raise exceptions.BadTarLocation(
            'Path "{directory}" is not a directory on-disk. '
            "Please check spelling and try again.".format(directory=directory)
        )

    arguments.tar_directory = directory


def _parse_rez_pip_arguments(text):
    """Process `text` as if it was sent to the `rez-pip` command and send the data back.

    Args:
        text (list[str]):
            User-provided arguments, split by spaces. These values
            should be whatever you'd normally pass to rez-pip.
            e.g. "--install black --python-version=3.7"

    Returns:
        :class:`argparse.Namespace`: All of the parsed arguments from `text`.

    """
    temporary_parser = argparse.ArgumentParser(
        description="A temporary parser to communicate with rez-pip's API.",
    )

    cli_pip.setup_parser(temporary_parser)

    return temporary_parser.parse_args(text)


def _get_install_context(arguments):
    """Create a Python context object for running the main shell command.

    This context will help us implement Rez package installs which use
    hashed variants as well as un-hashed variants.

    Args:
        arguments (:class:`argparse.ArgumentParser`): The user-parsed arguments.

    Returns:
        callable: Some callable Python object which is later used as a Python context.

    """
    if arguments.hashed_variants:
        return hashed_variant.do_nothing

    return hashed_variant.force_unhashed_variants


def _pip_install(arguments, prefix):
    """Install the given ``rez-pip`` arguments to the ``prefix`` folder.

    Args:
        arguments (:class:`argparse.Namespace`):
            The arguments coming from ``rez-pip``'s parser. Not the
            parsed arguments from ``rez_pip_boy``.
        prefix (str):
            An absolute path to a directory on-disk. This location is
            where the packages will be installed to.

    Returns:
        tuple[:class:`rez.packages.Variant`, str, str]:
            The installed variants and any print messages and error
            messages which were found during installation.

    """
    if not _is_older_rez(arguments):
        (
            installed_variants,
            _,
        ) = pip.pip_install_package(  # pylint: disable=unexpected-keyword-arg
            arguments.PACKAGE,
            pip_version=arguments.pip_ver,
            python_version=arguments.py_ver,
            release=arguments.release,
            prefix=prefix,
            extra_args=arguments.extra,
        )
    else:
        # Older Rez versions don't have the `prefix` or `extra_args` parameters
        # So we need to do more to get it to work.
        #
        with rez_configuration.patch_local_packages_path(prefix):
            installed_variants, _ = pip.pip_install_package(
                arguments.PACKAGE,
                pip_version=arguments.pip_ver,
                python_version=arguments.py_ver,
                release=False,
            )

    return installed_variants
