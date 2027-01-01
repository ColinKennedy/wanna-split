"""Pytest parse known and unknown args.

Suggestions that need one line to move first, with `--allow-reordering`.

From pytest, `src/_pytest/config/argparsing.py` at
eccdf3e55b5701fc05ac7b0361fb377b65b07695. See LICENSES.txt.
"""


class Parser:
    def parse_known_and_unknown_args(
        self,
        args: Sequence[str | os.PathLike[str]],
        namespace: argparse.Namespace | None = None,
    ) -> tuple[argparse.Namespace, list[str]]:
        """Parse the known arguments at this point, and also return the
        remaining unknown flag arguments.

        :returns:
            A tuple containing an argparse namespace object for the known
            arguments, and a list of unknown flag arguments.
        """
        strargs = [os.fspath(x) for x in args]
        if sys.version_info < (3, 12, 8) or (3, 13) <= sys.version_info < (3, 13, 1):
            # Older argparse have a bugged parse_known_intermixed_args.
            namespace, unknown = self.optparser.parse_known_args(strargs, namespace)
            assert namespace is not None
            unknown_flags: list[str] = []
            _lines_28_31(namespace, unknown, unknown_flags)
            return namespace, unknown_flags
        else:
            return self.optparser.parse_known_intermixed_args(strargs, namespace)


# WS208
# Line 29 moves above line 28, proven safe: it only stores a constant in `unknown_flags`, which nothing it passes uses
def _lines_28_31(namespace, unknown, unknown_flags):
    file_or_dir = getattr(namespace, FILE_OR_DIR)
    for arg in unknown:
        (unknown_flags if arg.startswith("-") else file_or_dir).append(arg)
