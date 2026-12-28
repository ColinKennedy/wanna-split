def _discover_external_directory(excludes=frozenset()):
    file_path = _get_first_external_path(excludes=excludes)
    if not file_path:
        raise RuntimeError('No directory was provided and the caller directory could not be found.')
    directory = os.path.dirname(file_path)
    if os.path.isdir(directory):
        return directory
    path = file_path
    parts = pathrip.split_os_path_asunder(path)
    if not parts:
        resolved = ''
    else:
        if parts[0] == 'build':
            parts[:] = parts[1:]
        all_sys_parts = [(sys_path, pathrip.split_os_path_asunder(sys_path)) for sys_path in sys.path]
        for name, version in iterbot.make_chains(parts):
            for sys_path, sys_parts in all_sys_parts:
                try:
                    next(iterbot.iter_sub_finder([name, version], sys_parts))
                except StopIteration:
                    continue
                resolved = sys_path
                break
            else:
                continue
            break
        else:
            resolved = ''
    if not resolved:
        raise RuntimeError('No directory was found. The found path "{file_path}" is not a valid file path. And no "real" path could be automatically found.'.format(file_path=file_path))
    return os.path.dirname(resolved)
