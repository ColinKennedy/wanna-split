"""Change configuration files that have a mapping, lack one or cannot be used."""

import contextlib
import pprint
import types
import typing


class SphinxFileBroken(Exception):
    """A configuration file which is not valid Python."""


class _Scenario(typing.NamedTuple):
    """The state of one ``conf.py`` and the step that fails, if any."""

    module: object = types.SimpleNamespace()
    code: str = "project = 'foo'\n"
    nodes: tuple = ()
    change: Exception | None = None
    opened: tuple = (None, None)


_MAPPED = types.SimpleNamespace(intersphinx_mapping={})
_NODES = (None, "assignment", "import", "assignment")

SCENARIOS = (
    _Scenario(module=SyntaxError("invalid syntax")),
    _Scenario(module=ImportError("no such module")),
    _Scenario(module=_MAPPED, nodes=_NODES),
    _Scenario(module=_MAPPED),
    _Scenario(module=_MAPPED, nodes=_NODES, change=RuntimeError("nothing changed")),
    _Scenario(module=_MAPPED, nodes=_NODES, opened=(None, PermissionError("w"))),
    _Scenario(),
    _Scenario(code=""),
    _Scenario(code="project = 'foo'"),
    _Scenario(opened=(FileNotFoundError("r"), None)),
    _Scenario(opened=(None, PermissionError("a"))),
)


def prepare(events, scenario):
    """Open the file with a fake that records each read, write and close."""

    @contextlib.contextmanager
    def open_file(path, mode):
        events.open(path, mode)
        try:
            yield types.SimpleNamespace(read=events.read, write=events.write)
        finally:
            events.close(path)

    events.import_conf_file.side_effect = (scenario.module,)
    events.open.side_effect = scenario.opened
    events.read.return_value = scenario.code
    events.parse.return_value = types.SimpleNamespace(
        get_code=lambda: "intersphinx_mapping = changed\n"
    )
    events.iter_nested_children.return_value = scenario.nodes
    events.change.side_effect = scenario.change
    links = {"rez": ("https://rez.example", None), "six": ("https://six.example", None)}
    return (links, "/documentation/conf.py"), {
        "conf_manager": types.SimpleNamespace(import_conf_file=events.import_conf_file),
        "exceptions": types.SimpleNamespace(SphinxFileBroken=SphinxFileBroken),
        "open": open_file,
        "os": types.SimpleNamespace(linesep="\n"),
        "parso": types.SimpleNamespace(parse=events.parse),
        "pprint": pprint,
        "_INTERSPHINX_TEMPLATE": "intersphinx_mapping = {intersphinx_mapping}",
        "_change_intersphinx_assignments": events.change,
        "_is_intersphinx_assignment": lambda node: node == "assignment",
        "_iter_nested_children": events.iter_nested_children,
    }
