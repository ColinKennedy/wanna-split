def run_from_request(package_request, tests, shell=''):
    package = packages.get_latest_package_from_string(package_request)
    if not package:
        raise exceptions.NoValidPackageFound('Request "{package_request}" doesn\'t match a Rez package.'.format(package_request=package_request))
    _LOGGER.debug('Found package "%s".', package)
    package_tests = package.tests or set()
    requirements = set()
    real_test_names = _get_test_names(tests, package_tests)
    for name in real_test_names:
        details = package_tests[name]
        if isinstance(details, collections.Mapping):
            requirements.update([str(item) for item in details.get('requires') or []])
    _LOGGER.debug('Expanded package/tests "%s/%s" into packages "%s".', package.name, tests, requirements)
    with _patch_main([package_request] + sorted(requirements), shell=shell):
        _main.run('env')
