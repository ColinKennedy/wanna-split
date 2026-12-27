# rez_developer_packages 33d13d42 rez_pip_boy/python/rez_pip_boy/core/_build_command.py
def main(build, install):  # pylint: disable=missing-raises-doc
    """Unpack a tar archive of some pip package and install it as a Rez package.

    Args:
        build (str):
            A temporary location to assemble the extracted files.
        install (str):
            The final folder where all unpacked files and folders will go.

    Raises:
        EnvironmentError:
            If the current Rez package + variant has no tar file to read from.

    """
    tar_path = _get_tar_path()

    if not os.path.isfile(tar_path):
        raise EnvironmentError(
            'Cannot install package. "{tar_path}" is missing.'.format(tar_path=tar_path)
        )

    paths = _extract_all(tar_path, build)
    _delete_children(install)
    _copy(paths, install)


def _get_tar_path():
    """Find the path on-disk where an installed Rez variant package lives.

    This file is **not** the same kind of tar.gz file you might install
    from a Rez package from pypi.org. It's the **results** of a rez-pip
    install. e.g. this variant is for a specific Rez package variant. It
    needs to match the user's variant, exactly.

    Returns:
        str: The absolute path to where the expected tar file lives.

    """
    package_name = os.environ["REZ_BUILD_PROJECT_NAME"]

    tar_directory = os.path.join(
        os.environ["PIP_BOY_TAR_LOCATION"],
        package_name,
    )
    sub_path = convert_variant_sub_path(os.environ["REZ_BUILD_VARIANT_SUBPATH"])

    tar_name = "{package_name}-{version}-{sub_path}.tar.gz".format(
        package_name=package_name,
        version=_get_expected_tar_version(),
        sub_path=sub_path,
    )

    return os.path.join(tar_directory, tar_name)


def _copy(paths, directory):
    """Copy every file and folder from `paths` into `directory`.

    Args:
        paths (iter[str]): All files and folders which came from the unpacked tar.
        directory (str): The chosen install directory for the Rez package.

    """
    for path in paths:
        destination = os.path.join(directory, os.path.basename(path))

        if os.path.isdir(path):
            shutil.copytree(path, destination)
        elif os.path.isfile(path):
            shutil.copy2(path, destination)
