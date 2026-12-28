class Bump(command.RezShellCommand):

    @classmethod
    def _run_command_with_results(cls, package, arguments):
        build_path = tempfile.mkdtemp(suffix='_pre_bump_build_path')
        pre_bump_build = True
        try:
            creator.build(package, build_path, packages_path=arguments.additional_paths)
        except RuntimeError:
            pre_bump_build = False
        paths = arguments.additional_paths
        with wrapping.keep_cwd(os.getcwd()):
            pre_bump_tests = _run_rez_test(package, paths=paths)
        error = ''
        post_bump_build = 'Not run'
        post_bump_tests = 'Not run'
        try:
            package = cls._bump(package, arguments.new, arguments.packages)
        except Exception:
            error = 'Bumping package "{package.name}" failed.'.format(package=package)
            _LOGGER.warning('Package "%s" bump failed.', package)
        else:
            build_path = tempfile.mkdtemp(suffix='_post_bump_build_path')
            post_bump_build = True
            try:
                creator.build(package, build_path, packages_path=arguments.additional_paths)
            except Exception:
                post_bump_build = False
            paths = arguments.additional_paths
            with wrapping.keep_cwd(os.getcwd()):
                post_bump_tests = _run_rez_test(package, paths=paths)
        results = _Results(pre_bump_build, pre_bump_tests, post_bump_build, post_bump_tests)
        return (error, results)
