def _transform_domains(directory):
    for directory in glob.glob(os.path.join(directory, _ENTITY_DIRECTORY_TEMPLATE)):

        def _is_state(name):
            return name in _STATE_NAMES
        domains = {name for name in os.listdir(directory) if not _is_state(name) and os.path.isdir(os.path.join(directory, name))}
        for domain in domains:
            layer_directory = os.path.join(directory, domain)
            paths = []
            for name in os.listdir(layer_directory):
                if name.endswith(_FORMAT_EXTENSIONS):
                    paths.append(os.path.join(layer_directory, name))
            if not paths:
                raise RuntimeError('No Layers found in "{directory}" directory.'.format(directory=layer_directory))
            if len(paths) > 1:
                raise RuntimeError('Multiple Layers "{paths}" were found when only one was expected.'.format(paths=paths))
            path = paths[0]

            def _is_known_weird_folder(parent):
                return 'cameracache' in parent and 'camera01' in parent
            name = os.path.basename(path)
            parent = os.path.dirname(path)
            for state in _STATE_NAMES:
                state_directory = os.path.join(parent, state)
                if os.path.isdir(state_directory):
                    if not _is_known_weird_folder(state_directory):
                        shutil.rmtree(state_directory)
                        os.makedirs(state_directory)
                else:
                    os.makedirs(state_directory)
                destination = os.path.join(state_directory, _get_stateful_name(name, state))
                shutil.copy2(path, destination)
            os.remove(path)
