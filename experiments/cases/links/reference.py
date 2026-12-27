# rez_developer_packages 33d13d42 rez_documentation_check/python/rez_documentation_check/cli.py
# inline: find_intersphinx_links.package -> dependency
def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    """Find every intersphinx key / URL that exists as a Python import but is not written to-disk.

    Args:
        package (:class:`rez.developer_package.DeveloperPackage`):
            The Rez package to use for finding existing intersphinx mapping data.
        sphinx_files_must_exist (bool, optional):
            If True and the "conf.py" files doesn't exist, raise an
            If exception. False and the file doesn't exist, don't error
            If and just keep moving. Default is False.

    Raises:
        :class:`.exceptions.SphinxFileMissing`:
            If the Sphinx conf.py is missing and `sphinx_files_must_exist` is True.

    Returns:
        dict[str, str]: The dependency Rez package + its API documentation URL.

    """
    root = os.path.dirname(package.filepath)

    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing(
            "conf.py is missing. Either set sphinx_files_must_exist to False "
            "or create a conf.py to continue."
        )

    links = find_intersphinx_links(package.requires or [])
    existing = get_existing_intersphinx_links(root)
    existing.update(links)

    return existing


def find_intersphinx_links(requirements):
    """Convert a Rez package's list of requirements into API documentation links.

    Args:
        requirements (iter[:class:`rez.utils.formatting.PackageRequest`]):
            The Package + version (if there is a version) information
            that will be used to query documentation details.

    Returns:
        dict[str, tuple[str, None]]:
            Get every Rez package and its URL help documentation, if found.

    """
    packages = set()

    for requirement in requirements:
        package = packages_.get_latest_package(
            requirement.name, range_=requirement.range_
        )

        if package:
            packages.add(package)

            continue

        _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)

    output = dict()

    finders = [url_help.find_package_documentation, url_help.find_api_documentation]

    for package in packages:
        for finder in finders:
            documentation = finder(package)

            if documentation:
                output[package.name] = (documentation, None)

                break

    return output
