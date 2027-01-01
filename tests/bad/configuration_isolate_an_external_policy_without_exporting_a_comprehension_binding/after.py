"""Isolate an external policy without exporting a comprehension binding.

Distinguish self-contained configuration policy from ordinary assignments.
"""


def build(request):
    _lines_8_12()

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# WS208
def _lines_8_12():
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]


# Was: and pkg.flags['enabled']
# Now: if pkg.flags['enabled']
def build_2(request):
    _lines_23_27()

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# WS208
def _lines_23_27():
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        if pkg.flags['enabled']
    ]
