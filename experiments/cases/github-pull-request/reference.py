# rez_developer_packages 33d13d42 rez_batch_process/python/rez_batch_process/core/gitter/github_link.py
# inline: _convert_to_github_user_names.user -> github_user
# inline: _get_reviewers.user -> contributor
class GithubAdapter(base_adapter.BaseAdapter):
    def create_pull_request(
        self, title, body, pull_request_data, user_data="", assignee=""
    ):
        """Make a pull request to GitHub, using the given information.

        It's recommended to always provide `user_data` because querying
        data from external sites like GitHub can be extremely slow.

        Args:
            title (str): The subject line of the pull request.
            body (str): A description of the pull request's changes. Make it good!
            pull_request_data (:attr:`.PullRequestDetails`):
                The URL to a hosted Git repository, the source (feature)
                branch to use for the pull request and the destination
                branch (usually master) for it to merge into.
            user_data (str, optional): A file path that is used to read cached user login,
                e-mail, and name information. If no information is given
                then it is queried before pull requests are created.
            assignee (str, optional):
                The name of a GitHub user to add to created PRs. Default: "".

        """
        if not user_data:
            user_data = get_all_users(
                self._token, self._base_url, verify=self._verify, write=True
            )
        else:
            user_data = _read_users_from_cache(user_data)

        data = _get_github_url_data(pull_request_data.url)
        repository = self._user.repository(data.owner, data.name)

        package_maintainers = _convert_to_github_user_names(
            self._package.authors or [], user_data
        )
        reviewers = self._get_reviewers(
            repository, package_maintainers, fallback_reviewers=self._fallback_reviewers
        )

        try:
            pull_request = repository.create_pull(
                title, pull_request_data.destination, pull_request_data.source, body
            )
        except github3_exceptions.UnprocessableEntity as error:
            _LOGGER.warning(
                'Pull request failed. This may happen if "%s" already has a pull request '
                'but fould happen for basically any reason. Check output "%s" for details.',
                pull_request_data.source,
                error.errors,
            )

            if error.code != 422:
                _LOGGER.exception(
                    'Pull request was prevented because of this error, "%s".', error
                )

                raise

        # Add another parameter for an optional assignee, here
        if assignee:
            try:
                assignee_ = next(user for user in user_data if user.login == assignee)
            except StopIteration:
                _LOGGER.exception('No user could be found for "%s".', assignee)
            else:
                pull_request.assignees = [assignee_]

        # This next line adds the reviewers to the already-created-pull
        # request. It's an awkward syntax but oh well.
        #
        pull_request.create_review_requests(reviewers=reviewers)

    def _get_reviewers(self, repository, package_maintainers, fallback_reviewers=None):
        """Get the GitHub users that will be added to the pull request.

        The logic does like this

        - Prioritize authors written in each Rez package
        - The use the repository owner
        - If there are still people missing, find repository contributors
        - If there still aren't enough people to fill 3 slots, use the
          fallback reviewers list (if it exists) get 3-or-more people on the
          review.

        Args:
            repository (:class:`github3.github.GitHub`):
                The GitHub instance that is used to get users to add to
                the pull request.
            package_maintainers (list[str]):
                The GitHub login names written in the Rez package's list
                of authors. This list may be incomplete if the written
                Rez package author could not be "linked" to a GitHub login.
            fallback_reviewers (list[str], optional):
                The usernames of people are added to reviews in case
                no reviewers could be found for the Rez package or the
                repository. Default is None.

        Returns:
            list[str]: The GitHub logins of each person to add the pull request.

        """
        if not fallback_reviewers:
            fallback_reviewers = []

        authors = package_maintainers
        owner = repository.owner.login

        if owner not in authors:
            authors.append(owner)

        for user in repository.contributors():
            login = user.login

            if login not in authors:
                authors.append(login)

        authors += fallback_reviewers

        return authors


def _convert_to_github_user_names(package_authors, github_users):
    """Change the Rez package raw author list into GitHub logins.

    There's no established convention for Rez package author names. Some
    people put their personal login, other's put their e-mail, others
    write their full name.

    This function's job is to reason, as best as it can, what that
    person's GitHub login could be.

    Important:
        This function is not guaranteed to return a result for
        everything written in `package_authors`. It will only return a
        result if the function is reasonably confident that a match was
        found.

    Args:
        package_authors (list[str]):
            The people responsible for the Rez package.
        github_users (list[:attr:`_User`]):
            Name, e-mail, login, etc details about every GitHub user.
            This will be used as a reference to get actual GitHub user names.

    Returns:
        list[str]: The found GitHub user logins.

    """
    output = []

    for author in package_authors:
        for user in github_users:
            if user.login in author or user.name in author or author in user.bio:
                output.append(user.login)

                break
        else:
            _LOGGER.warning(
                'Author "%s" could not be converted into a GitHub user.', author
            )

    return output


def _get_github_url_data(url):
    """Find information such as repository owner, repository name, etc from a GitHub URL.

    Args:
        url (str): The website / address which may be a GitHub-related URL.

    Returns:
        :attr:`_ParsedRepository` or NoneType: The found GitHub information, if any.

    """
    for expression in _CONVENTIONS:
        match = expression.match(url)

        if match:
            data = match.groupdict()

            return _ParsedRepository(
                data["protocol"], data["base"], data["owner"], data["repository_name"]
            )

    return None
