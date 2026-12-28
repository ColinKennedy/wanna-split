def main(text: typing.List[str]) -> None:
    """Parse the user input and run the :ref:`rez_build_helper` terminal command.

    Args:
        text: Unparsed user input to use.

    """
    arguments = _parse_arguments(text)

    if arguments.verbose:
        logger = logging.getLogger("rez_build_helper")
        level = logging.DEBUG
        logger.setLevel(level)

        for handler in logger.handlers:
            handler.setLevel(level)

    source = os.environ["REZ_BUILD_SOURCE_PATH"]
    destination = os.environ["REZ_BUILD_INSTALL_PATH"]

    _LOGGER.debug('Build Source: "%s" directory.', source)
    _LOGGER.debug('Build Install: "%s" directory.', destination)

    filer.clean(destination)

    filer.build(
        source,
        destination,
        hdas=arguments.hdas,
        items=arguments.items,
        eggs=arguments.eggs,
        shared_python_packages=arguments.shared_python_packages,
        symlink=arguments.symlink,
        symlink_folders=arguments.symlink_folders,
        symlink_files=arguments.symlink_files,
    )
