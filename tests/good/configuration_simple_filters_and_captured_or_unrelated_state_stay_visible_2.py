"""Simple filters and captured or unrelated state stay visible.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``build`` in
bad/configuration_isolate_an_external_policy_without_exporting_a_comprehension_binding.
"""


def build(request):
    compiler.options.packages = [p.title for p in catalog.entries]
    if request is None:
        request = default_request()
    destination = locate(request)
    return compile_to(request, destination)
