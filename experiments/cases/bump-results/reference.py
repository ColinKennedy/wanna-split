# rez_developer_packages 33d13d42 rez_batch_plugins/python/rez_batch_plugins/plugins/bump.py
class Bump(command.RezShellCommand):
    @classmethod
    def _run_command_with_results(cls, package, arguments):
        """Run the main bump command on a Rez package.

        Args:
            package (:class:`rez.developer_package.DeveloperPackage`):
                The Rez package that will be changed. Any command
                run by this function will do so while cd'ed into the
                directory of this package.

                To be clear, this Rez package represents one of the downstream packages
                whose version + dependenc(ies) will be changed.
            arguments (:class:`argparse.Namespace`):
                The user-provided, plug-in specific arguments.
                Specifically, this should bring in

                - The command that the user wants to run, per-package
                - The name of the ticket that will be used for git branches
                - The option to "raise an exception if any error occurs"
                  or whether it's OK to continue.

        Returns:
            str: Any error message that occurred from this command, if any.

        """
        build_path = tempfile.mkdtemp(suffix="_pre_bump_build_path")
        pre_bump_build = True

        try:
            creator.build(package, build_path, packages_path=arguments.additional_paths)
        except RuntimeError:
            pre_bump_build = False

        pre_bump_tests = _run_test(package, paths=arguments.additional_paths)

        error = ""
        post_bump_build = "Not run"
        post_bump_tests = "Not run"

        try:
            package = cls._bump(package, arguments.new, arguments.packages)
        except Exception:  # pylint: disable=broad-except
            error = 'Bumping package "{package.name}" failed.'.format(package=package)
            _LOGGER.warning('Package "%s" bump failed.', package)
        else:
            build_path = tempfile.mkdtemp(suffix="_post_bump_build_path")
            post_bump_build = True

            try:
                creator.build(
                    package, build_path, packages_path=arguments.additional_paths
                )
            except Exception:  # pylint: disable=broad-except
                post_bump_build = False

            post_bump_tests = _run_test(package, paths=arguments.additional_paths)

        results = _Results(
            pre_bump_build, pre_bump_tests, post_bump_build, post_bump_tests
        )

        return error, results


def _run_test(package, paths=None):
    with wrapping.keep_cwd(os.getcwd()):
        # Many Rez tests are run assuming that the user is cd'ed
        # into the Rez package so we need to change directory here.
        #
        return _run_rez_test(package, paths=paths)
