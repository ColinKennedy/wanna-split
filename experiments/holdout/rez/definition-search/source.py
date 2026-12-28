def _find_package_definitions(directory, name):
    """Find every Rez package matching some name in a folder on-disk.

    Args:
        directory (str): An absolute path to a folder that has Rez packages in it.
        name (str): The name of the Rez package to search for.

    Returns:
        set[:class:`rez.packages_.DeveloperPackage`]:
            The found packages. Usually, this will only ever have
            one package if found or empty, if not found. But if any
            duplicate packages are found, those will get returned, too.

    """
    matches = set()

    for root, _, files in os.walk(directory):
        for name_ in files:
            if name_ in rez_configuration.REZ_PACKAGE_NAMES:
                try:
                    package = packages_.get_developer_package(root)
                except IndexError:
                    # You can't access a Rez package after modifying it
                    # so if we encounter a package that was already modified
                    # in the same repository, just ignore this error.
                    #
                    # Reference: https://github.com/nerdvegas/rez/issues/857
                    #
                    # TODO : If the issue above is ever solved, remove this try/except
                    #
                    continue
                except schema.SchemaError:
                    # The package is invalid. Just skip it
                    _LOGGER.warning('Folder "%s" has an invalid Rez package.', root)

                    continue
                except (
                    rez_exceptions.InvalidPackageError,
                    rez_exceptions.PackageMetadataError,
                ):
                    # This happens in one of two scenarios:
                    # 1. The Rez package file found is invalid
                    # 2. There's a package.py file in the Rez package itself
                    #    and is being parsed as if it's a Rez package file, even though it isn't.
                    #
                    # There's not a lot that can be done about either case. So just ignore it.
                    _LOGGER.warning(
                        'Folder "%s" thought it found a Rez package but it has broken metadata. '
                        "Maybe it's not a Rez package?",
                        root,
                    )

                    continue
                except rez_exceptions.ResourceError:
                    # This happens when there's a file like package.py
                    # but it's not actually a Rez package. An error
                    # occurs because there's some kind of import in the
                    # file which Rez cannot load.
                    #
                    _LOGGER.warning(
                        'Folder "%s" contains a Rez package file which can\'t be imported. '
                        "Maybe it's not a Rez package?",
                        root,
                    )
                except rez_exceptions.RezError:
                    _LOGGER.exception(
                        'Folder "%s" found a package file but it raised a Rez error.',
                        root,
                    )

                    continue

                if package.name == name:
                    matches.add(package)

    return matches
