"""Simple filters and captured or unrelated state stay visible.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``build`` in
bad/configuration_isolate_an_external_policy_without_exporting_a_comprehension_binding.
"""


def build(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]
    return request


def build_2(request):
    compiler.options.packages = [p.title for p in catalog.entries]
    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


def build_3(request):
    compiler.options.packages = catalog.entries
    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: if pkg.title is not None and pkg.title.startswith('ui-')
# Now: if pkg.title is not None and pkg.visible
def build_4(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.visible
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: and pkg.flags['enabled']
# Now: and pkg.active
def build_5(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.active
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: pkg.title for pkg in catalog.entries
# Now: catalog.title for pkg in catalog.entries
def build_6(request):
    compiler.options.packages = [
        catalog.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: and pkg.flags['enabled']
# Now: and defaults.flags['enabled']
def build_7(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and defaults.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: and pkg.flags['enabled']
# Now: and pkg.flags[request.key]
def build_8(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags[request.key]
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: pkg.title for pkg in catalog.entries
# Now: pkg.title for pkg in request.entries
def build_9(request):
    compiler.options.packages = [
        pkg.title for pkg in request.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: pkg.title for pkg in catalog.entries
# Now: pkg.title for pkg in compiler.options.packages
def build_10(request):
    compiler.options.packages = [
        pkg.title for pkg in compiler.options.packages
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: compiler.options.packages = [
# Now: request.options.packages = [
def build_11(request):
    request.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: compiler.options.packages = [
# Now: get_compiler().options.packages = [
def build_12(request):
    get_compiler().options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: compiler.options.packages = [
# Now: backup = compiler.options.packages = [
def build_13(request):
    backup = compiler.options.packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: compiler.options.packages = [
# Now: packages = [
def build_14(request):
    packages = [
        pkg.title for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: pkg.title for pkg in catalog.entries
# Now: (last := pkg.title) for pkg in catalog.entries
def build_15(request):
    compiler.options.packages = [
        (last := pkg.title) for pkg in catalog.entries
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)


# Was: pkg.title for pkg in catalog.entries
# Now: pkg.title for pkg in catalog.entries for sub in pkg.items
def build_16(request):
    compiler.options.packages = [
        pkg.title for pkg in catalog.entries for sub in pkg.items
        if pkg.title is not None and pkg.title.startswith('ui-')
        and pkg.flags['enabled']
    ]

    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)
