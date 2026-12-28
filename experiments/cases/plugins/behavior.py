"""Register checkers, contexts, private plugins and a class that is neither."""

import inspect


class _Private:
    """Never registered, whatever it can do."""


class Checker:
    """Has the complete interface of a checker."""

    get_long_code = get_order = run = None


class Context:
    """Lacks ``get_long_code``, so it can only be a context."""

    get_order = run = None


class Neither:
    """Has no part of either interface."""


SCENARIOS = (
    (),
    (_Private, _Private(), Checker, Context),
    (Checker, Checker()),
    (Context, Neither, Checker),
)


def prepare(events, scenario):
    """Report ``Context`` and ``Checker`` as known in the scenario that repeats them."""
    known = (Checker,) if len(scenario) == 2 else ()
    events.get_checkers.return_value = known
    events.get_contexts.return_value = (Context,) if len(scenario) == 4 else ()
    return (scenario,), {
        "inspect": inspect,
        "get_checkers": events.get_checkers,
        "get_contexts": events.get_contexts,
        "register_checker": events.register_checker,
        "register_context": events.register_context,
    }
