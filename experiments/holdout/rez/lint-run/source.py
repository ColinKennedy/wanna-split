def lint(
    directory, disable=frozenset(), vimgrep=False, recursive=False, verbose=False,
):
    """Print out issues with the Rez package(s) starting at a directory on-disk.

    Args:
        directory (str):
            The absolute path to a folder on-disk where at least one Rez
            package can be found.
        disable (set[str], optional):
            The issue codes that should be skipped by during this run.
            The default behavior skips nothing.
        vimgrep (bool, optional):
            If True, print out the lint information as path, row, and
            column information. If False, print the lint information in
            a more "human-readable" format. Default is False.
        recursive (bool, optional):
            If True, find every Rez package starting from `directory`.
            If False, only get the Rez package in the current directory.
            Default is False.
        verbose (bool, optional):
            If True, print the lint messages without summarizing any of its data.
            If False, only print 1-to-2 line summaries of each found issue.
            Default is False.

    Returns:
        list[:class:`.Description`]: Get the found issues.

    """
    _register_internal_plugins()
    _register_external_plugins()

    packages, invalids = _find_rez_packages(directory, recursive=recursive)

    output = set()
    processed_packages = []

    for package in packages:
        context = check_context.Context(
            package, list(processed_packages), vimgrep=vimgrep, verbose=verbose,
        )
        context["processed_checker"] = []
        context["processed_contexts"] = []

        for manager in sorted(
            registry.get_contexts(),
            key=operator.methodcaller("get_order"),
            reverse=True,
        ):
            manager.run(package, context)
            context["processed_contexts"].append(manager)

        for checker in sorted(
            registry.get_checkers(),
            key=operator.methodcaller("get_order"),
            reverse=True,
        ):
            if checker.get_long_code() in disable:
                context["processed_contexts"].append(
                    {"checker": checker, "status": "skipped"}
                )

                continue

            results = checker.run(package, context)
            context["processed_contexts"].append(
                {"checker": checker, "status": "ran", "results": results}
            )
            output.update(results)

        processed_packages.append(package)

    for directory_ in invalids:
        location = message_description.Location(
            path=directory_, row=-1, column=-1, text="",
        )
        code = base_checker.Code(short_name="D", long_name="invalid-schema")

        output.add(
            message_description.Description(
                ["Package has invalid attributes."],
                location,
                code=code,
                full="Try running `rez-build` and Rez will report the exact error.",
            )
        )

    return sorted(output)
