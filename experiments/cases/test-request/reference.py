# rez_developer_packages 33d13d42 rez_test_env/python/rez_test_env/core/environment.py
def run_from_request(package_request, tests, shell=""):
    """Convert a Rez package + tests.

    See Also:
        https://github.com/nerdvegas/rez/wiki/Basic-Concepts#package-requests

    Args:
        package_request (str):
            The user's raw CLI input. It can be any Rez package request.
        tests (iter[str]):
            The user's raw CLI test input. These could be real test
            names, like "my_foo_unittest", or a glob expression, like
            "my_*_unittest".
        shell (str, optional):
            If provided, this shell will be used for rez-env instead of
            the user's current shell. Default: "".

    Raises:
        :class:`.NoValidPackageFound`:
            If `package_request` doesn't match a valid Rez package'

    """
    package = packages.get_latest_package_from_string(package_request)

    if not package:
        raise exceptions.NoValidPackageFound(
            'Request "{package_request}" doesn\'t match a Rez package.'.format(
                package_request=package_request
            )
        )

    _LOGGER.debug('Found package "%s".', package)

    requirements = _expand_requirements(package, tests)

    with _patch_main([package_request] + sorted(requirements), shell=shell):
        _main.run("env")


def _expand_requirements(package, tests):
    """Convert a list of Rez test names into Rez package requests.

    Args:
        package (:class:`rez.packages.Package`):
            The Rez package to read test commands from. This package is
            **not** included in the output.
        tests (iter[str]):
            The user's raw CLI test input. These could be real test
            names, like "my_foo_unittest", or a glob expression, like
            "my_*_unittest".

    Returns:
        set[str]:
            The requirements needed to resolve `package` + the given
            `tests`.

    """
    package_tests = package.tests or set()
    requirements = set()

    real_test_names = _get_test_names(tests, package_tests)

    for name in real_test_names:
        details = package_tests[name]

        # Not all rez-test commands define extra requirements. Only add
        # the ones which do.
        #
        if isinstance(details, collections.Mapping):
            requirements.update([str(item) for item in details.get("requires") or []])

    _LOGGER.debug(
        'Expanded package/tests "%s/%s" into packages "%s".',
        package.name,
        tests,
        requirements,
    )

    return requirements
