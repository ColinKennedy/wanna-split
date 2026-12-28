# rez_developer_packages 33d13d42 rez_pip_boy/python/rez_pip_boy/cli.py
# inline: _add_installer_arguments.parser -> installer
# inline: _add_build_from_source_arguments.parser -> source_builder
def _parse_arguments(text):
    """Get the ``rez-pip`` command arguments + the directory where installed files should go.

    Args:
        text (list[str]): User-provided arguments, split by spaces.

    Raises:
        Exception: If `text` is invalid input.

    Returns:
        tuple[str, :class:`argparse.Namespace`]:
            The raw text to parse with `rez-pip` and the parsed arguments
            needed by `rez_pip_boy`.

    """
    parser = argparse.ArgumentParser(
        description="A thin wrapper around ``rez-pip`` to transform an installed package "
        "back into a source package.",
    )

    description = "All commands of this CLI."
    subparsers = parser.add_subparsers(help=description, description=description)

    description = 'Download from pip and "install" the pseudo-source package.'
    installer = subparsers.add_parser(
        "install",
        help=description,
        description=description,
    )

    description = "Build a --no-dependencies pseudo-source into an installed package."
    source_builder = subparsers.add_parser(
        "build-from-source",
        help=description,
        description=description,
    )

    _add_installer_arguments(installer)
    _add_build_from_source_arguments(source_builder)
    _add_verbose_argument(installer)
    _add_verbose_argument(source_builder)

    return parser.parse_args(text)


def _add_installer_arguments(parser):
    """Add all of the options for ``rez_pip_boy install``.

    Args:
        parser (argparser.ArgumentParser): The location where the arguments will go.

    """
    parser.add_argument(
        "request",
        help=(
            "The package request to download with pip and install. "
            'e.g. "six", "six==1.14.0", "six-1+<2", etc.'
        ),
    )

    parser.add_argument(
        "--install-directory",
        required=True,
        help=(
            "The package request to download with pip and install. "
            'e.g. "six", "six==1.14.0", "six-1+<2", etc.'
        ),
    )

    parser.add_argument(
        "--tar-directory",
        default=_NOT_SET,
        help=(
            "The directory on-disk to place tar files. "
            "By default this goes to $PIP_BOY_TAR_LOCATION"
        ),
    )

    parser.add_argument(
        "--python-version",
        required=True,
        help="The major.minor version to install to. e.g. 3.9.",
    )

    parser.add_argument(
        "--hashed-variants",
        action="store_true",
        help="Install Rez packages using a hashed variant folder names.",
    )

    parser.add_argument(
        "--no-make-folders",
        action="store_true",
        help="When included, folders will not be automatically created for you. "
        "If a folder doesn't exist, the script exits.",
    )

    parser.add_argument(
        "--keep-temporary-files",
        action="store_true",
        help=(
            "When included, no files will be automatically cleaned up. "
            "You'll be responsible for deleting them."
        ),
    )

    parser.add_argument(
        "--no-dependencies",
        action="store_true",
        help=(
            "By default, rez_pip_boy is an inserted dependency to all builds. "
            "Adding this flag inlines rez_pip_boy so there's no dependency. "
        ),
    )

    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="When enabled rez-pip won't print anything to the terminal.",
    )

    parser.set_defaults(execute=_install)


def _add_build_from_source_arguments(parser):
    parser.add_argument(
        "--build-directory",
        help="A temporary location to assemble the extracted files.",
    )

    parser.add_argument(
        "--install-directory",
        help="The final folder where all unpacked files and folders will go.",
    )

    parser.set_defaults(execute=_build_from_source)
