"""Finish all lookups before constructing records.

A named stage can hide an eager intermediate list that has no binding.
"""


def compile_form(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(entry)) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)
