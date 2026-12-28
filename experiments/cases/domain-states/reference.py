# uri_alab cae1d97e convert.py
# inline: _get_domains => domains
# inline: _get_first_layer.directory -> layer_directory
# inline: _make_states.directory -> parent
def _transform_domains(directory):
    for directory in glob.glob(os.path.join(directory, _ENTITY_DIRECTORY_TEMPLATE)):
        for domain in _get_domains(directory):
            path = _get_first_layer(os.path.join(directory, domain))
            _make_states(path)
            os.remove(path)


def _get_domains(directory):
    """Find every Domain Layer name in ``directory``.

    Args:
        directory (str):
            The absolute path to a root :ref:`Entity` folder which may or may
            not contain any Domain inner folders.
            e.g. ``"entity/camera_generic01"``.

    Returns:
        set[str]: The name of each found Domain Layer, if any.

    """

    def _is_state(name):
        return name in _STATE_NAMES

    return {
        name
        for name in os.listdir(directory)
        if not _is_state(name) and os.path.isdir(os.path.join(directory, name))
    }


def _get_first_layer(directory):
    paths = []

    for name in os.listdir(directory):
        if name.endswith(_FORMAT_EXTENSIONS):
            paths.append(os.path.join(directory, name))

    if not paths:
        raise RuntimeError(
            'No Layers found in "{directory}" directory.'.format(
                directory=directory,
            )
        )

    if len(paths) > 1:
        raise RuntimeError(
            'Multiple Layers "{paths}" were found when only one was expected.'.format(
                paths=paths,
            )
        )

    return paths[0]


def _make_states(path):
    def _is_known_weird_folder(directory):
        return "cameracache" in directory and "camera01" in directory

    name = os.path.basename(path)
    directory = os.path.dirname(path)

    for state in _STATE_NAMES:
        state_directory = os.path.join(directory, state)

        if os.path.isdir(state_directory):
            if not _is_known_weird_folder(state_directory):
                shutil.rmtree(state_directory)
                os.makedirs(state_directory)
        else:
            os.makedirs(state_directory)

        destination = os.path.join(state_directory, _get_stateful_name(name, state))
        shutil.copy2(path, destination)
