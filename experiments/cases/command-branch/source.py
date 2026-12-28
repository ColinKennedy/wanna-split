class RezShellCommand(base.BaseCommand):

    @classmethod
    def _create_pull_request(cls, package, configuration, cached_users='', fallback_reviewers=None, base_url=''):
        if not fallback_reviewers:
            fallback_reviewers = []
        repository = rez_git.get_repository(package)
        current_branch = repository.active_branch
        url = rez_git.get_repository_url_from_repository(repository)
        adapter = git_registry.get_remote_adapter(package, url, configuration.token, fallback_reviewers=fallback_reviewers, base_url=base_url, verify=configuration.ssl_no_verify)
        if not adapter:
            raise NotImplementedError('No adapter could be found for git repository "{url}".'.format(url=url))
        title = 'Ran command "{configuration.command}" on Rez package "{package.name}".'.format(configuration=configuration, package=package)
        _ = configuration
        template = textwrap.dedent('            Hello, World!\n\n            This PR was created automatically.\n\n            ## Who this PR is for\n\n            Anyone that maintains ``{package.name}``\n\n            ## What should you do\n\n            **Approve the PR :)**\n            ')
        body = template.format(package=package)
        commit_message = cls._get_commit_message(package.name)
        pull_request_name = configuration.pull_request_name
        if '{package' not in pull_request_name:
            pull_request_name += '_{package.name}'
        branch_template = pull_request_name.format(package=package)
        with _reset_repository_state(repository, current_branch):
            origin = repository.remote(name='origin')
            origin.pull(current_branch)
            base_branch_name = branch_template

            def _has_branch(repository, branch):
                for existing in repository.branches:
                    if existing.name == branch:
                        return True
                return False
            branch = base_branch_name
            index = 1
            while _has_branch(repository, branch):
                branch = base_branch_name + '_{index}'.format(index=index)
                index += 1
            new_branch_name = branch
            new_branch = repository.create_head(new_branch_name)
            new_branch.checkout()
            git_link.add_everything_in_repository(repository)
            repository.index.commit(commit_message)
            origin = repository.remote(name='origin')
            with wurlitzer.pipes() as pipes:
                try:
                    origin.push(refspec='{new_branch.name}:{new_branch.name}'.format(new_branch=new_branch))
                except exc.GitCommandError as error:
                    if error.status == 128:
                        _LOGGER.exception('Package "%s" could not be pushed.', package)
                        _LOGGER.error('Check to make sure you have access to "%s".', url)
                        raise
                    if error.status != 403:
                        raise
                    _LOGGER.exception('Package "%s" could not be pushed.', package)
                    return
            stdout, stderr = pipes
            if 'error: failed to push some refs to ' in stdout.read():
                raise RuntimeError('Could not push to "{new_branch}".'.format(new_branch=new_branch))
            elif stderr.read():
                raise RuntimeError(stderr)
            try:
                adapter.create_pull_request(title, body, base_adapter.PullRequestDetails(url, new_branch.name, current_branch.name), user_data=cached_users, assignee=configuration.assignee)
            except github3_exceptions.UnprocessableEntity as error:
                _LOGGER.exception("Pull request could not be completed. It's ususally a permissions error.")
                _LOGGER.exception('Error "%s".', error)
            except github3_exceptions.ConnectionError:
                _LOGGER.exception('Connection was interrupted.')
