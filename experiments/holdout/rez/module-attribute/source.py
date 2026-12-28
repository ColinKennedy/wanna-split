def _module_has_attribute(module, namespace):
    """Check if a Python module has an attribute/class.

    Args:
        module (module):
            The root that will be used to query attributes and classes.
        namespace (str):
            A dot-separated list of attributes to look up.
            Usually, this will just be a single item such as
            "MyClass" or "my_attribute" but it could also be
            "MyClass.NestedClass.my_attribute".

    Returns:
        bool: If `namespace` is not accessble within `module`.

    """
    inner_namespace = module
    module_directory = os.path.dirname(module.__file__)
    previous_module = module.__file__

    for part in namespace.split("."):
        try:
            inner_namespace = getattr(inner_namespace, part)
        except AttributeError:
            return False

        path = previous_module

        if hasattr(inner_namespace, "__file__"):
            previous_module = inner_namespace.__file__
        else:
            path = previous_module

        if not filer.in_directory(path, module_directory):
            # Normally when an attribute is queried inside of a module,
            # the attribute is literally in that Python file.
            #
            # But because Python supports shared namespaces, this gets a bit complex.
            #
            # e.g. "backports.lru_cache". The "backports" namespace may temporarily point to
            #      another backports namespace directory, such as "backports/weakref/__init__.py"
            #      but "backports.lru_cache" isn't inside of that folder. It's actually in a
            #      completely separate directory. So we use :func:`filer.in_directory`
            #      to catch this edge case and return False.
            #
            return False

    return True
