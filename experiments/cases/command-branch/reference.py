# rez_developer_packages 33d13d42 rez_batch_process/python/rez_batch_process/core/plugins/command.py
class RezShellCommand(base.BaseCommand):
    @classmethod
    def _create_pull_request(  # pylint: disable=too-many-arguments,too-many-locals
        cls,
        package,
        configuration,
        cached_users="",
        fallback_reviewers=None,
        base_url="",
    ):
        """Make a pull request for whatever changes were done to a Rez package.

        Args:
            package (:class:`rez.packages_.Package`):
                The object that should either have a git repository defined
                or is itself inside of a git repository.
            configuration (:attr:`Configuration`):
                A set of options for creating the pull request. It
                contains the shell command that will be run on the Rez
                package, the authentication string that is used to
                connect to GitHub / bitbucket, and a string prefix to
                use for creating the pull requests.
            cached_users (str, optional):
                The path to the cached remote users, if one exists.
                Basically, querying users in sites like GitHub
                takes a ton of time, which causes re-running
                ``rez_batch_process`` to be very slow. This
                parameter lets you cache the so user data doesn't need
                to be queried over and over.
            fallback_reviewers (list[str]):
                The usernames of people who will be assigned to pull
                requests if there are not enough people to review the change.
            base_url (str, optional):
                The API url that is used if the user needs to access
                a non-standard remote location. For example, if the
                user is working in GitHub Enterprise and not regular
                GitHub, they'll need to provide a `base_url` to the
                GitHub Enterprise URL to authenticate. Default: "".

        Raises:
            NotImplementedError:
                If the package's repository's git URL is hosted by
                something that this tool doesn't know how to process.

        """
        if not fallback_reviewers:
            fallback_reviewers = []

        repository = rez_git.get_repository(package)
        current_branch = repository.active_branch

        url = rez_git.get_repository_url_from_repository(repository)
        adapter = git_registry.get_remote_adapter(
            package,
            url,
            configuration.token,
            fallback_reviewers=fallback_reviewers,
            base_url=base_url,
            verify=configuration.ssl_no_verify,
        )

        if not adapter:
            raise NotImplementedError(
                'No adapter could be found for git repository "{url}".'.format(url=url)
            )

        title = 'Ran command "{configuration.command}" on Rez package "{package.name}".'.format(
            configuration=configuration, package=package
        )
        # TODO : Change this spot to actually use the repository's default branch
        body = cls._get_pull_request_body(package, configuration)
        commit_message = cls._get_commit_message(package.name)

        pull_request_name = configuration.pull_request_name

        if "{package" not in pull_request_name:
            pull_request_name += "_{package.name}"

        branch_template = pull_request_name.format(package=package)

        with _reset_repository_state(repository, current_branch):
            origin = repository.remote(name="origin")
            origin.pull(current_branch)

            new_branch_name = _get_unique_branch(repository, branch_template)
            new_branch = repository.create_head(new_branch_name)
            new_branch.checkout()

            git_link.add_everything_in_repository(repository)
            repository.index.commit(commit_message)
            origin = repository.remote(name="origin")

            with wurlitzer.pipes() as pipes:
                try:
                    origin.push(
                        refspec="{new_branch.name}:{new_branch.name}".format(
                            new_branch=new_branch
                        )
                    )
                except exc.GitCommandError as error:
                    if error.status == 128:
                        _LOGGER.exception('Package "%s" could not be pushed.', package)
                        _LOGGER.error(
                            'Check to make sure you have access to "%s".', url
                        )

                        raise
                    if (
                        error.status != 403
                    ):  # Some other error other than a permissions error
                        raise

                    # Push was forbidden
                    # TODO : Do something better than just a log + return here
                    _LOGGER.exception('Package "%s" could not be pushed.', package)

                    return

            stdout, stderr = pipes

            if "error: failed to push some refs to " in stdout.read():
                raise RuntimeError(
                    'Could not push to "{new_branch}".'.format(new_branch=new_branch)
                )
            elif stderr.read():
                raise RuntimeError(stderr)

            try:
                adapter.create_pull_request(
                    title,
                    body,
                    base_adapter.PullRequestDetails(
                        url, new_branch.name, current_branch.name
                    ),
                    user_data=cached_users,
                    assignee=configuration.assignee,
                )
            except github3_exceptions.UnprocessableEntity as error:
                _LOGGER.exception(
                    "Pull request could not be completed. It's ususally a permissions error."
                )
                _LOGGER.exception('Error "%s".', error)
            except github3_exceptions.ConnectionError:
                # Example github3.exceptions.ConnectionError: <class 'requests.exceptions.ConnectionError'>: A connection-level exception occurred: ('Connection aborted.', BadStatusLine("''",))
                # Reference: https://github.com/psf/issues/2364
                #
                _LOGGER.exception("Connection was interrupted.")

    @staticmethod
    def _get_pull_request_body(package, _):
        """str: Convert a Rez package into a description for pull requests from this class."""
        template = textwrap.dedent(
            """\
            Hello, World!

            This PR was created automatically.

            ## Who this PR is for

            Anyone that maintains ``{package.name}``

            ## What should you do

            **Approve the PR :)**
            """
        )

        return template.format(package=package)


def _get_unique_branch(repository, base_branch_name):
    """Get a git branch name that has not been used before by a repository.

    Args:
        repository (:class:`git.Repo`):
            The Git repository that will be used to query existing branch names.
        base_branch_name (str):
            A suggested branch name that will be used to find a unique
            name. If `base_branch_name` is not a current branch in `repository` then
            `base_branch_name` will be returned by this function.

    Returns:
        str: The found unique branch name.

    """

    def _has_branch(repository, branch):
        for existing in repository.branches:
            if existing.name == branch:
                return True

        return False

    branch = base_branch_name
    index = 1

    while _has_branch(repository, branch):
        branch = base_branch_name + "_{index}".format(index=index)
        index += 1

    return branch
