"""Simple filters and captured or unrelated state stay visible.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``build`` in
bad/configuration_isolate_an_external_policy_without_exporting_a_comprehension_binding.
"""


# Was: if pkg.title is not None and pkg.title.startswith('ui-')
# Now: if pkg.title is not None and pkg.visible
def build(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.visible
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)
