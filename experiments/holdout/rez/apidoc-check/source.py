def check(text, directory=""):
    """Look for Sphinx API documentation .rst files that need to be created.

    Args:
        text (list[str]):
            The user's raw input options. These will be parsed into
            options and used to control the execution of this function.
            e.g. ['"python --output-dir documentation/source/api"', "--no-strict"].
        directory (str, optional):
            The folder that will be cd'ed into while the
            ``sphinx-apidoc`` main function is running.

    Raises:
        :class:`.DirectoryDoesNotExist`: If the given `directory` is not a folder on-disk.
        :class:`.NoDryRun`: If the user does not include the "--dry-run" flag in `text`.
        RuntimeError: If for whatever reason ``sphinx-apidoc`` fails to run.

    Returns:
        tuple[set[str], set[str], set[str]]:
            The files of file paths that would be created by the
            ``sphinx-apidoc`` command, the files that would remain
            unchanged, and the files in that currently exist in the
            destination folder that do not point to any Python modules
            (and should be removed).

    """
    if not directory:
        directory = os.getcwd()

    if not os.path.isabs(directory):
        directory = os.path.normcase(os.path.join(os.getcwd(), directory))

    if not os.path.isdir(directory):
        raise check_exception.DirectoryDoesNotExist(
            'Path "{directory}" is not a directory. Check your spelling and try again.'.format(
                directory=directory
            ),
        )

    arguments = _get_sphinx_apidoc_arguments(text)

    if not arguments.dryrun:
        raise check_exception.NoDryRun(
            'Command "{text}" must have --dry-run in its arguments'.format(text=text)
        )

    with wrapping.keep_cwd(directory):
        os.chdir(directory)

        with wrapping.capture_pipes() as output:
            function = _get_apidoc_main_function()
            function(text)

        stdout, stderr = output

    if stderr:
        raise RuntimeError(
            'Input "{text}" caused sphinx-apidoc to fail while running.'.format(
                text=text
            )
        )

    files_that_sphinx_sees = apidoc_patcher.parse(stdout.strip())
    existing_files = set(glob.glob(os.path.join(arguments.destdir, "*")))

    files_to_skip = existing_files.intersection(files_that_sphinx_sees)
    files_to_add = files_that_sphinx_sees - files_to_skip
    files_to_remove = existing_files - files_to_add - files_to_skip

    return (files_to_add, files_to_skip, files_to_remove)
