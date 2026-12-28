"""Check packages with no requirements, no repeats, one repeat and two repeats."""

import collections
import types
import typing


class _Requirement(typing.NamedTuple):
    """The only part of a Rez request that the checker reads."""

    name: str
    range: str


SCENARIOS = (
    (),
    ("python-2", "rez-1"),
    ("python-2", "rez-1", "python-3"),
    ("six-1", "python-2", "rez-1", "six-2", "python-3", "six-3"),
)


def prepare(events, scenario):
    """Give the class a base that provides what each concrete checker defines."""
    events.get_list_attribute.return_value = [
        _Requirement(*text.split("-")) for text in scenario
    ]
    events.get_long_code.return_value = "duplicate-requires"
    events.package_parser.get_definition_row.return_value = 7
    events.package_parser.get_line_at_row.return_value = "requires = ["
    base = type(
        "BaseChecker",
        (),
        {
            "_attribute_name": "requires",
            "_get_list_attribute": events.get_list_attribute,
            "get_long_code": events.get_long_code,
        },
    )
    package = types.SimpleNamespace(filepath="/packages/tool/package.py")
    return (package, None), {
        "base_checker": types.SimpleNamespace(BaseChecker=base, Code=events.Code),
        "collections": collections,
        "message_description": events.message_description,
        "package_parser": events.package_parser,
    }
