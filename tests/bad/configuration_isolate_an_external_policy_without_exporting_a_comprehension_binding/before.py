"""Isolate an external policy without exporting a comprehension binding.

Distinguish self-contained configuration policy from ordinary assignments.
"""


def build(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: and pkg.flags['enabled']
# Now: if pkg.flags['enabled']
def build_2(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        if pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)
