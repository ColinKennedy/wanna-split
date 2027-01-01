"""Links can extract a stage without delegating both loops.

Check the split planner without calling a model.

The first loop resolves packages, the second picks documentation. Either stage
alone earns a name. Moving both just forwards the result.
"""


def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)
    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing('conf.py is missing. Either set sphinx_files_must_exist to False or create a conf.py to continue.')
    links = _lines_14_30(package)
    existing = get_existing_intersphinx_links(root)
    existing.update(links)
    return existing


# WS201
def _lines_14_21(package):
    requirements = package.requires or []
    packages = set()
    for requirement in requirements:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            packages.add(dependency)
            continue
        _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)
    return packages


# WS201
def _lines_22_29(packages):
    output = dict()
    finders = [url_help.find_package_documentation, url_help.find_api_documentation]
    for dependency in packages:
        for finder in finders:
            documentation = finder(dependency)
            if documentation:
                output[dependency.name] = (documentation, None)
                break
    return output


# WS201
def _lines_14_30(package):
    packages = _lines_14_21(package)
    output = _lines_22_29(packages)
    links = output
    return links
