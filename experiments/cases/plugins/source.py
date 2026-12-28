def register_plugins(plugins):
    contexts = get_contexts()
    checkers = get_checkers()
    for plugin in plugins:
        if not inspect.isclass(plugin):
            name = plugin.__class__.__name__
        else:
            name = plugin.__name__
        private = name.startswith('_')
        if private:
            continue
        attributes = ['get_long_code', 'get_order', 'run']
        for name in attributes:
            if not hasattr(plugin, name):
                is_checker = False
                break
        else:
            is_checker = True
        if is_checker:
            if plugin not in checkers:
                register_checker(plugin)
        else:
            attributes = ['get_order', 'run']
            for name in attributes:
                if not hasattr(plugin, name):
                    is_context = False
                    break
            else:
                is_context = True
            if is_context:
                if plugin not in contexts:
                    register_context(plugin)
            else:
                raise NotImplementedError('Plugin "{plugin}" is not a recognized type.'.format(plugin=plugin))
