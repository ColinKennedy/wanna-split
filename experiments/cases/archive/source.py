def main(build, install):
    package_name = os.environ['REZ_BUILD_PROJECT_NAME']
    tar_directory = os.path.join(os.environ['PIP_BOY_TAR_LOCATION'], package_name)
    sub_path = convert_variant_sub_path(os.environ['REZ_BUILD_VARIANT_SUBPATH'])
    tar_name = '{package_name}-{version}-{sub_path}.tar.gz'.format(package_name=package_name, version=_get_expected_tar_version(), sub_path=sub_path)
    tar_path = os.path.join(tar_directory, tar_name)
    if not os.path.isfile(tar_path):
        raise EnvironmentError('Cannot install package. "{tar_path}" is missing.'.format(tar_path=tar_path))
    paths = _extract_all(tar_path, build)
    _delete_children(install)
    directory = install
    for path in paths:
        destination = os.path.join(directory, os.path.basename(path))
        if os.path.isdir(path):
            shutil.copytree(path, destination)
        elif os.path.isfile(path):
            shutil.copy2(path, destination)
