def bump(package, minor=0, absolute=False, normalize=False):
    if not absolute and (not minor):
        raise ValueError('Nothing to do. No value was given to `minor`.')
    if absolute and minor < 0:
        raise ValueError('Minor "{minor}" cannot be less than zero when absolute is True.'.format(minor=minor))
    version = package.version or ''
    if not version:
        raise RuntimeError('No version exists so Package "{package}" could not be bumped.'.format(package=package))

    def _bump(version, position, value, absolute=False):
        version = copy.deepcopy(version)
        if position == 'minor':
            if absolute:
                new_value = value
            else:
                new_value = int(str(version.minor)) + value
            new_token = version_.NumericToken(str(new_value))
            version.tokens[1] = new_token
            version._str = None
            return version
        raise NotImplementedError('Need to support non-minor bumps.')

    def _normalize(version, position):
        version = copy.deepcopy(version)
        version.tokens[position + 1:] = [version_.NumericToken('0') if str(token).isdigit() else token for token in version.tokens[position + 1:]]
        version._str = None
        return version
    positions = []
    if minor:
        positions.append(('minor', minor))
    for position, value in positions:
        version = _bump(version, position, value, absolute=absolute)
    if normalize:
        version = _normalize(version, positions[-1][1])
    path = package.filepath
    with open(path, 'r') as handler:
        code = handler.read()
    graph = parso.parse(code)
    try:
        assignment = parso_utility.find_assignment_nodes('version', graph)[-1]
    except IndexError:
        assignment = None
    prefix = ' '
    if assignment:
        prefix = assignment.children[0].prefix.strip('\n') or prefix
    node = tree.String('"{version}"'.format(version=version), (0, 0), prefix=prefix)
    graph = convention.insert_or_append(node, graph, assignment, 'version')
    with filesystem.make_path_writable(os.path.dirname(os.path.dirname(path))):
        with serialise.open_file_for_write(path) as handler:
            handler.write(graph.get_code())
