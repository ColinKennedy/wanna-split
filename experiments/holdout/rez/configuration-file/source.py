def get_conf_file(directory):
    """Find the Sphinx settings conf.py file.

    Args:
        directory (str):
            The root folder for (presumably) a Rez package. The folder
            should be above the "documentation" folder.


    Raises:
        SphinxFileBroken:
            If there is a found documentation file but it is invalid.

    Returns:
        str: The absolute path to the Sphinx conf.py file, if it exists.

    """
    common_conventions = [
        ("documentation", "source", SETTINGS_FILE),
        ("docs", "source", SETTINGS_FILE),
        ("documentation", SETTINGS_FILE),
        ("docs", SETTINGS_FILE),
    ]

    for option in common_conventions:
        path = os.path.join(directory, *option)

        if os.path.isfile(path):
            if not _is_sphinx_configuration_file(path):
                raise exceptions.SphinxFileBroken(
                    'Path "{path}" was found but is an invalid conf.py file.'.format(
                        path=path
                    )
                )

            return path

    return _guess_conf_file(directory)
