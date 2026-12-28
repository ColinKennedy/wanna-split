def get_data(directory='', matches='', resolve=True, excludes=frozenset()):

    def _check_directory(directory):
        """Check to make sure `directory` exists."""
        if directory and os.path.isdir(directory):
            raise ValueError('Directory "{directory}" is not a Rez package.'.format(directory=directory))
        if directory:
            raise RuntimeError('Directory "{directory}" does not exist and could not get a Rez package.'.format(directory=directory))
        raise ValueError('No directory was given and no automatic Rez package could be found.')

    def _return_true(_):
        return True

    def _matches(text, pattern):
        return text.startswith(pattern) or fnmatch.fnmatch(text, pattern)
    if not matches:
        matches = _return_true
    elif isinstance(matches, six.string_types):
        matches = functools.partial(_matches, pattern=matches)
    if not directory:
        caller_directory = _discover_external_directory(excludes=excludes)
        if not os.path.isdir(caller_directory):
            raise ValueError('Text "{directory}" is not a directory.'.format(directory=caller_directory))
        _LOGGER.debug('Directory "%s" was found.', caller_directory)
        package = finder.get_nearest_rez_package(caller_directory)
        if not package:
            raise RuntimeError('Directory "{directory}" is not in a Rez package.'.format(directory=caller_directory))
    else:
        package = finder.get_nearest_rez_package(directory)
    _LOGGER.debug('Found package "%s".', package)
    if not package:
        _check_directory(directory)
    if not package.help:
        return []
    package_directory = os.path.dirname(package.filepath)
    if isinstance(package.help, six.string_types):
        help_ = [[rez_configuration.DEFAULT_HELP_LABEL, package.help]]
    else:
        help_ = package.help or []
    output = []
    for key, path in help_:
        if not matches(key):
            continue
        path_ = path
        if resolve:
            resolved_path = os.path.normcase(os.path.join(package_directory, path))
            if os.path.exists(resolved_path):
                path_ = resolved_path
        output.append([key, path_])
    return output
