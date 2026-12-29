"""Compare the approved menu_path rewrites with the source on success and failure."""

from __future__ import annotations

import functools
import hashlib
import json
import unittest
from dataclasses import dataclass
from pathlib import Path
from types import CodeType
from typing import Protocol, TypedDict, cast

_REVISIONS = Path(__file__).parent / "results" / "colin-kennedy" / "revisions.json"


@dataclass(frozen=True)
class Case:
    """One menu lookup to replay."""
    name: str
    ref: str | None
    path: str
    action: str
    error: str | None = None
    triggered: str | None = None


class Injected(Exception):
    """Stop at a particular callback before applying its effects."""


class _Record(Protocol):
    def __call__(self, *event: object) -> None: ...


class _Entry(TypedDict, total=False):
    text: str
    enabled: bool
    separator: bool
    submenu: bool
    checked: bool


class _Result(TypedDict):
    checked: object
    path: object


class _Outcome(TypedDict, total=False):
    error: str
    args: tuple[object, ...]
    result: _Result
    calls: list[tuple[object, ...]]
    triggers: list[str]
    checked: list[str]


class _MenuPath(Protocol):
    def __call__(
        self, quick: object, host: object, ref: str | None, path: str, action: str
    ) -> _Result: ...


@dataclass(frozen=True)
class Item:
    """A fake menu item that records each access."""
    key: str
    record: _Record
    title: str = ""
    text: str = ""
    items: tuple[Item, ...] | None = None
    sub: Item | str | None = None

    def property(self, name: str) -> str:
        """Record the read and return the title or text."""
        self.record("property", self.key, name)

        return {"title": self.title, "text": self.text}[name]


class MenuHost:
    """Act as the registry and record the effects of one menu_path request."""

    def __init__(self, failure: int | None):
        """Raise at the access numbered `failure`."""
        self.failure = failure
        self.calls: list[tuple[object, ...]] = []
        self.triggers: list[str] = []
        self.checked: set[str] = set()
        self.quick = object()
        self.file, self.edit = _menu_tree(self.record)
        self.refs = {
            "file": self.file,
            **{key: Item(key, self.record) for key in ("bar", "empty", "popup")},
        }

    def record(self, *event: object) -> None:
        """Log an event and fail if it is the chosen one."""
        self.calls.append(event)

        if len(self.calls) == self.failure:
            raise Injected(self.failure)

    def resolve_or_raise(self, ref: str) -> Item:
        """Look up a reference that must exist."""
        self.record("resolve_or_raise", ref)

        return self.refs[ref]

    def resolve(self, ref: str) -> Item | None:
        """Look up a reference that may be missing."""
        self.record("resolve", ref)

        return self.refs.get(ref)

    def root(self, receiver: MenuHost, ref: str | None) -> list[Item]:
        """Record the root lookup."""
        self.record("root", receiver is self, ref)

        if isinstance(ref, str):
            obj = receiver.resolve_or_raise(ref)

            if obj.key in ("file", "popup"):
                return [self.file]

            if obj.key == "empty":
                return []

        return [self.file, self.edit]

    def clean(self, text: str) -> str:
        """Drop mnemonic markers from a title."""
        self.record("clean", text)

        return str(text or "").replace("&", "").strip()

    def is_menu(self, item: Item) -> bool:
        """Tell whether an item has children."""
        self.record("is_menu", item.key)

        return item.items is not None

    def children(self, menu: Item) -> list[Item]:
        """List a menu's children."""
        self.record("children", menu.key)

        return list(cast("tuple[Item, ...]", menu.items))

    def qml(self, item: Item, name: str) -> Item | str | None:
        """Return the submenu stored on an item."""
        self.record("qml", item.key, name)

        return item.sub

    def qml_object(self, item: Item, name: str) -> Item | None:
        """Return the submenu as a QML object."""
        self.record("qml_object", item.key, name)
        sub = self.qml(item, name)

        return sub if isinstance(sub, Item) else None

    def describe(self, item: Item) -> _Entry:
        """Summarize one item."""
        self.record("describe", item.key)
        entry: _Entry = {
            "text": self.clean(item.text or item.title),
            "enabled": item.key != "disabled",
            "separator": item.key == "separator",
            "submenu": item.sub is not None,
        }

        if item.key == "png":
            entry["checked"] = item.key in self.checked

        return entry

    def entries(self, menu: Item) -> list[_Entry]:
        """Summarize every child of a menu."""
        self.record("entries", menu.key)

        return [self.describe(child) for child in self.children(menu)]

    def reply(
        self, path: list[str], entry: dict[str, object]
    ) -> dict[str, object]:
        """Build the reply for a path."""
        self.record("reply", tuple(path), tuple(entry.items()))

        return dict(
            ok=True, path=path, **{k: v for k, v in entry.items() if k != "submenu"}
        )

    def trigger(self, receiver: object, item: Item) -> None:
        """Activate an item."""
        self.record("trigger", receiver is self.quick, item.key)

        if item.key == "separator":
            raise ValueError("Cannot trigger a separator")

        if item.key == "disabled":
            raise ValueError("Action 'Delete' is disabled")

        if item.key == "png":
            self.checked.symmetric_difference_update((item.key,))

        self.triggers.append(item.key)
        self.record("pump", item.key)

    def load_menu_path(self, code: CodeType) -> _MenuPath:
        """Bind the reviewed snippet to this host without importing the project."""
        scope = {
            "__builtins__": {
                "ValueError": ValueError,
                "enumerate": enumerate,
                "next": next,
                "zip": zip,
            },
            "_menu_root": self.root,
            "_clean": self.clean,
            "is_menu": self.is_menu,
            "_menu_items_of": self.children,
            "_qml_object": self.qml_object,
            "_qml_call": self.qml,
            "_describe_menu_item": self.describe,
            "_trigger_item": self.trigger,
            "menu_entries": self.entries,
            "_entry_reply": self.reply,
        }
        exec(code, scope)  # noqa: S102

        return cast("_MenuPath", scope["menu_path"])


class MenuPathTests(unittest.TestCase):
    """Verify what the client sees, including any partial state on failure."""

    def test_existing_calls_and_failures_stay_in_order(self) -> None:
        """Rewrites make the same calls and failures in order."""
        original, unaided, guided = _reviewed_programs()
        checks = 0

        for case in _all_cases():
            normal = _probe(original, case, None)
            self.assertEqual(normal.get("error"), case.error, case.name)
            self.assertEqual(
                normal["triggers"],
                [case.triggered] if case.triggered else [],
                case.name,
            )

            if case.triggered == "png":
                self.assertIs(normal["result"]["checked"], True)
                self.assertEqual(normal["result"]["path"], ["File", "Export", "PNG"])

            # Fail one call at a time, including the pump after a successful trigger.
            for position in range(len(normal["calls"]) + 1):
                failure = position or None
                expected = normal if not failure else _probe(original, case, failure)

                if failure:
                    self.assertEqual(expected["error"], "Injected")
                    self.assertEqual(expected["calls"], normal["calls"][:failure])

                for label, program in (("unaided", unaided), ("guided", guided)):
                    with self.subTest(
                        example=case.name, version=label, fail_at=failure
                    ):
                        self.assertEqual(_probe(program, case, failure), expected)

                checks += 1

        (trial,) = json.loads(_REVISIONS.read_bytes())["trials"]["ce577d"]
        self.assertEqual(checks, trial["checks"])


@functools.cache
def _all_cases() -> tuple[Case, ...]:
    """The menu lookups to replay."""
    return (
        Case("invalid action first", "missing", "File", "open", "ValueError"),
        Case("missing reference", "missing", "", "check", "KeyError"),
        Case("no segments", None, " >  >> ", "trigger"),
        Case("empty direct", "file", "", "check"),
        Case("empty bar", "empty", "", "list"),
        Case("no roots", "empty", "File", "list", "ValueError"),
        Case("bar title", "bar", "F&ILE", "trigger"),
        Case("popup owner", "popup", "File > Open", "check"),
        Case("root check", None, "File", "check"),
        Case("no items", None, "Edit", "list"),
        Case("missing root", None, "Save", "trigger", "ValueError"),
        Case("missing item", "file", "Save", "check", "ValueError"),
        Case("missing nested", "bar", "File > Export > EPS", "list", "ValueError"),
        Case("duplicate first wins", "file", "OPEN", "trigger", triggered="open"),
        Case("direct list fallback", "file", "Open", "list"),
        Case("direct check", "file", "Open", "check"),
        Case("unicode casefold", None, "File > STRASSE", "trigger", triggered="street"),
        Case("sibling after leaf", None, "File > Open > Straße", "check"),
        Case("disabled", "file", "Delete", "trigger", "ValueError"),
        Case("disabled check", "file", "Delete", "check"),
        Case("separator", "file", "&", "trigger", "ValueError"),
        Case("submenu list", "file", "Export", "list"),
        Case("submenu check", "file", "Export", "check"),
        Case("submenu trigger", "file", "Export", "trigger"),
        Case("scalar submenu", "file", "Odd", "trigger"),
        Case("deep toggle", None, "  fILE >> &export > png > ", "trigger", triggered="png"),
        Case("deep list", "bar", "File > Export > PNG", "list"),
        Case("direct deep check", "file", "Export > PNG", "check"),
        Case("nested menu title", "file", "More > About", "check"),
    )


def _read_versions() -> tuple[str, str, str]:
    """Read the original and both rewrites."""
    (pair,) = json.loads(_REVISIONS.read_bytes())["trials"]["ce577d"]
    source = pair["baselineRequest"].removeprefix(
        "revise this function for readability\n\n"
    )
    texts = source, pair["versions"]["unaided"], pair["versions"]["guided"]

    return texts


def _reviewed_programs() -> tuple[CodeType, ...]:
    """Run only the three copies reviewed with the gallery, never a fresh model reply."""
    texts = _read_versions()

    if tuple(hashlib.sha256(text.encode()).hexdigest() for text in texts) != (
        "492546d64a121939e726a66f1d115b15a7c9d815b9ce58233dec3cc6abbb4db5",
        "1d47e033284cac924bde07988a51fc19ec5bb8f36596d81aa35add3df45887cc",
        "e1e4d99c6af8df942a55940cbea06a55608da4065ef05628173003b292251ddc",
    ):
        raise ValueError("Review the menu_path examples before executing them.")

    return tuple(compile(text, "menu_path.py", "exec") for text in texts)




def _menu_tree(record: _Record) -> tuple[Item, Item]:
    """Give File duplicate labels and nested menus, and leave Edit empty."""
    export = Item("export", record, "Export", items=(Item("png", record, text="PNG"),))
    file = Item(
        "file",
        record,
        " &File ",
        items=(
            Item("open", record, text="&Open"),
            Item("duplicate", record, text="OPEN"),
            Item("separator", record),
            Item("disabled", record, text="Delete"),
            Item("street", record, text="Straße"),
            Item("link", record, text="E&xport", sub=export),
            Item("odd", record, text="Odd", sub="scalar"),
            Item(
                "more", record, "Help", "More", (Item("about", record, text="About"),)
            ),
        ),
    )
    edit = Item("edit", record, "&Edit", items=())

    return file, edit


def _call_menu(case: Case, code: CodeType, host: MenuHost) -> _Outcome:
    """Run the snippet and keep its reply or error."""
    menu_path = host.load_menu_path(code)

    try:
        result = menu_path(host.quick, host, case.ref, case.path, case.action)
    except (ValueError, KeyError, Injected) as error:
        outcome: _Outcome = {"error": type(error).__name__, "args": error.args}
    else:
        outcome = {"result": result}

    return outcome


def _probe(code: CodeType, case: Case, failure: int | None) -> _Outcome:
    """Capture the reply or error and all effects up to that point."""
    host = MenuHost(failure)
    outcome = _call_menu(case, code, host)

    return {
        **outcome,
        "calls": host.calls,
        "triggers": host.triggers,
        "checked": sorted(host.checked),
    }


if __name__ == "__main__":
    unittest.main()
