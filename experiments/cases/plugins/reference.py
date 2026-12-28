# rez_developer_packages 33d13d42 rez_lint/python/rez_lint/core/registry.py
# inline: _is_private => private
# inline: _has_checker_interface => is_checker
# inline: _has_context_interface => is_context
def register_plugins(plugins):
    """Add plugins to ``rez_lint``.

    Args:
        plugins (iter[:class:`.BaseChecker` or :class:`.BaseContext`]):
            The class objects that will be added ``rez_lint``.

    Raises:
        NotImplementedError: If a plugin of unknown type is given as `plugins`.

    """
    contexts = get_contexts()
    checkers = get_checkers()

    for plugin in plugins:
        if _is_private(plugin):
            continue

        if _has_checker_interface(plugin):
            if plugin not in checkers:
                register_checker(plugin)
        elif _has_context_interface(plugin):
            if plugin not in contexts:
                register_context(plugin)
        else:  # pragma: no cover
            raise NotImplementedError(
                'Plugin "{plugin}" is not a recognized type.'.format(plugin=plugin)
            )


def _is_private(plugin):
    """bool: Check if the plugin is meant to be registered."""
    if not inspect.isclass(plugin):
        name = plugin.__class__.__name__
    else:
        name = plugin.__name__

    return name.startswith("_")


def _has_checker_interface(plugin):
    """bool: Make sure `plugin` will work with ``rez_lint``."""
    attributes = ["get_long_code", "get_order", "run"]

    for name in attributes:
        if not hasattr(plugin, name):
            return False

    return True


def _has_context_interface(plugin):
    """bool: Make sure `plugin` will work with ``rez_lint``."""
    attributes = ["get_order", "run"]

    for name in attributes:
        if not hasattr(plugin, name):
            return False

    return True
