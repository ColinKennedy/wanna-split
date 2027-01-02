"""A single value between two steps keeps them apart.

Copies of one operation, and neighbors that hand over a single value.
"""


class GithubAdapter(base_adapter.BaseAdapter):

    def create_pull_request(self, title, body, pull_request_data, user_data='', assignee=''):
        if not user_data:
            user_data = get_all_users(self._token, self._base_url, verify=self._verify, write=True)
        else:
            user_data = _read_users_from_cache(user_data)
        data = _lines_14_22(pull_request_data)
        repository = self._user.repository(data.owner, data.name)
        package_maintainers = _lines_24_34(self, user_data)
        reviewers = _lines_35_47(package_maintainers, repository, self)
        try:
            pull_request = repository.create_pull(title, pull_request_data.destination, pull_request_data.source, body)
        except github3_exceptions.UnprocessableEntity as error:
            _LOGGER.warning('Pull request failed. This may happen if "%s" already has a pull request but fould happen for basically any reason. Check output "%s" for details.', pull_request_data.source, error.errors)
            if error.code != 422:
                _LOGGER.exception('Pull request was prevented because of this error, "%s".', error)
                raise
        if assignee:
            try:
                assignee_ = next((user for user in user_data if user.login == assignee))
            except StopIteration:
                _LOGGER.exception('No user could be found for "%s".', assignee)
            else:
                pull_request.assignees = [assignee_]
        pull_request.create_review_requests(reviewers=reviewers)


# WS201
def _lines_14_22(pull_request_data):
    url = pull_request_data.url
    for expression in _CONVENTIONS:
        match = expression.match(url)
        if match:
            data = match.groupdict()
            data = _ParsedRepository(data['protocol'], data['base'], data['owner'], data['repository_name'])
            break
    else:
        data = None
    return data


# WS201
def _lines_24_34(self, user_data):
    package_authors = self._package.authors or []
    github_users = user_data
    output = []
    for author in package_authors:
        for github_user in github_users:
            if github_user.login in author or github_user.name in author or author in github_user.bio:
                output.append(github_user.login)
                break
        else:
            _LOGGER.warning('Author "%s" could not be converted into a GitHub user.', author)
    package_maintainers = output
    return package_maintainers


# WS201
def _lines_35_47(package_maintainers, repository, self):
    fallback_reviewers = self._fallback_reviewers
    if not fallback_reviewers:
        fallback_reviewers = []
    authors = package_maintainers
    owner = repository.owner.login
    if owner not in authors:
        authors.append(owner)
    for contributor in repository.contributors():
        login = contributor.login
        if login not in authors:
            authors.append(login)
    authors += fallback_reviewers
    reviewers = authors
    return reviewers
