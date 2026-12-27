def get_namespace(object_):
    """Find the full, dot-separated namespace for a Python object.

    Important:
        In Python 2, staticmethods are not supported.

    Args:
        object_ (object): A class, function, method, or module. e.g. :func:`textwrap.dedent`.

    Raises:
        NotImplementedError: If no namespace can be found for `object_`.

    Returns:
        str: The found name, e.g. "textwrap.dedent".

    """
    module = _get_module(object_)
    is_method_wrapper = _is_method_wrapper(object_)

    if not is_method_wrapper:
        # If `object_` is not a dunder method like ``__call__``, Python
        # 3 has a cool attribute called ``__qualname__`` which can be
        # used to get what we need.
        #
        try:
            # Reference: https://www.python.org/dev/peps/pep-3155/
            return "{module}.{object_.__qualname__}".format(
                module=module, object_=object_
            )
        except AttributeError:
            pass

    name = object_.__name__

    if inspect.isfunction(object_) or inspect.isclass(object_):
        return "{module}.{name}".format(module=module, name=name)

    if inspect.ismethod(object_) or is_method_wrapper:
        # method-caller is for "dunder" Python methods, like `__call__`, `__add__`, etc.
        class_ = object_.__self__

        if class_ is None:
            class_ = object_.im_self

        if class_ is None:
            class_ = object_.im_class

        try:
            class_name = class_.__name__
        except AttributeError:
            class_name = class_.__class__.__name__

        return "{module}.{class_name}.{name}".format(
            module=module,
            class_name=class_name,
            name=name,
        )

    raise NotImplementedError(
        'Object "{object_}" is not currently supported.'.format(object_=object_)
    )
