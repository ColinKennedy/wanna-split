"""Moves starting values along with the code that replaces them.

Check the candidate boundaries before the planner ranks or rejects them.

`package` gets another value here, but the caller still passes it.
"""


def f(package, arguments):
    paths = arguments.additional_paths
    pre_build = build(package, paths, 'pre_bump_build_path', RuntimeError)
    return _lines_12_26(arguments, package, paths, pre_build)


def _lines_12_26(arguments, package, paths, pre_build):
    pre_tests = run_tests(package, paths)
    error = ''  # split
    post_build = 'Not run'
    post_tests = 'Not run'
    try:
        bump_package_file(package, arguments)
        package = finder.get_nearest_rez_package(finder.get_package_root(package))
    except Exception:
        error = 'Bumping package "{}" failed.'.format(package.name)
        LOGGER.warning('Package "%s" bump failed.', package)
    else:
        post_build = build(package, paths, 'post_bump_build_path', Exception)
        post_tests = run_tests(package, paths)
    results = Results(pre_build, pre_tests, post_build, post_tests)
    return error, results  # split
