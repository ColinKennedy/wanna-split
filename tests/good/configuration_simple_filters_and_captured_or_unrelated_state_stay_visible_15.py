"""Simple filters and captured or unrelated state stay visible.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``build`` in
bad/configuration_isolate_an_external_policy_without_exporting_a_comprehension_binding.
"""


# Was: pkg.title for pkg in catalog.entries
# Now: (last := pkg.title) for pkg in catalog.entries
def build(request):
    compiler.options.packages = [
        (last := pkg.title) for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)
