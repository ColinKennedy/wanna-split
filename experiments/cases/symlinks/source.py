def bake_from_current_environment(directory, force=False):
    paths = pather.get_paths_from_environment(os.environ.items())
    if not paths:
        raise EnvironmentError('bake_from_current_environment cannot be run because you are not in a Rez environment.')
    for path in paths:
        package = finder.get_nearest_rez_package(path)
        root = inspection.get_packages_path_from_package(package)
        relative_directory = os.path.relpath(path, root)
        destination_directory = os.path.join(directory, relative_directory)
        destination_root = os.path.dirname(destination_directory)
        if not os.path.isdir(destination_root):
            os.makedirs(destination_root)
        if force and os.path.exists(destination_directory):
            os.remove(destination_directory)
        os.symlink(path, destination_directory)
