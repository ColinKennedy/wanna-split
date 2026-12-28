"""Report on nothing, on some of everything, and on packages the user left out.

The original adds a left out package to the skips as it is, without a reason, so
printing it fails. The inlined code has to fail in the same way.
"""

import operator
import types
import typing


class _Invalid(Exception):
    """A broken package and what is wrong with it."""

    def get_package(self):
        """Give the package itself."""
        return self.args[0]

    def get_path(self):
        """Give the path of its definition."""
        return self.args[0].path

    def get_full_message(self):
        """Give the message that only a verbose report shows."""
        return f"full details of {self}"

    def __str__(self):
        """Give the short message."""
        return self.args[1]


class _Package(typing.NamedTuple):
    """The parts of a Rez package that end up in a report."""

    name: str

    @property
    def path(self):
        """Give the folder of the package."""
        return f"/packages/{self.name}"


class _Skip(typing.NamedTuple):
    """A package that the command does not need to change."""

    package: _Package
    path: str
    reason: str


class _Scenario(typing.NamedTuple):
    """The options and how each found package turns out."""

    rez_packages: tuple[str, ...] = ()
    patterns: tuple[str, ...] = ()
    verbose: bool = False
    found: tuple[str, ...] = ()
    invalid: tuple[str, ...] = ()
    skipped: tuple[str, ...] = ()


_FOUND = ("tool", "library", "ignore_b", "broken", "ignore_a")
_SOME = _Scenario(
    patterns=("ignore_*",),
    found=_FOUND,
    invalid=("unreadable", "empty"),
    skipped=("documented", "archived"),
)
SCENARIOS = (
    _Scenario(),
    _SOME,
    _SOME._replace(verbose=True),
    _Scenario(("ignore_a", "ignore_b"), ("ignore_*",), found=("ignore_a", "ignore_b")),
    _Scenario(("tool",), verbose=True, found=("tool",)),
    _Scenario(("tool",), found=_FOUND),
)


def _split(packages, patterns):
    """Match the start of a name, which is all that these patterns need."""
    ignored = [
        (package, pattern)
        for package in packages
        for pattern in patterns
        if package.name.startswith(pattern.rstrip("*"))
    ]
    names = {package.name for package, _ in ignored}
    return ignored, [package for package in packages if package.name not in names]


def _report(packages, **_):
    """Call every package named ``broken`` invalid."""
    good = [package for package in packages if package.name != "broken"]
    return good, [
        _Invalid(package, "cannot be cloned")
        for package in packages
        if package not in good
    ]


def prepare(events, scenario):
    """Find the packages of a scenario without searching a folder."""
    arguments = types.SimpleNamespace(
        command="shell",
        ignore_patterns=scenario.patterns,
        maximum_repositories=2,
        maximum_rez_packages=5,
        packages_path="/packages",
        rez_packages=scenario.rez_packages,
        search_packages_path="/extra",
        verbose=scenario.verbose,
    )
    events.resolve_arguments.side_effect = lambda patterns, *paths: (
        patterns,
        *([path] for path in paths),
    )
    events.registry.get_package_finder.return_value.return_value = (
        [_Package(name) for name in scenario.found],
        [_Invalid(_Package(name), "cannot be read") for name in scenario.invalid],
        [
            _Skip(_Package(name), f"/packages/{name}", "nothing to do")
            for name in scenario.skipped
        ],
    )
    events.split_the_ignored_packages.side_effect = _split
    events.get_package_name.side_effect = lambda item: item[0].name
    events.worker.report.side_effect = _report
    events.finder.get_package_root.side_effect = lambda package: package.path
    events.sys.exit.side_effect = SystemExit
    return (arguments, None), {
        "_get_package_name": events.get_package_name,
        "_resolve_arguments": events.resolve_arguments,
        "_split_the_ignored_packages": events.split_the_ignored_packages,
        "finder": events.finder,
        "operator": operator,
        "print": events.print,
        "registry": events.registry,
        "sys": events.sys,
        "worker": events.worker,
    }
