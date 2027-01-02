"""Isolate an external policy without exporting a comprehension binding.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``build`` in
bad/configuration_isolate_an_external_policy_without_exporting_a_comprehension_binding.
"""


# Was: and pkg.flags['enabled']
# Now: if pkg.flags['enabled']
def build(request):
    _lines_13_17()

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# WS208
def _lines_13_17():
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        if pkg.flags['enabled']
    ]
